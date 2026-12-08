from datetime import date

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required, industrialist_required
from industries.models import IndustrialUnit
from .forms import ComplianceRecordForm, ComplianceRuleForm
from .models import ComplianceRecord, ComplianceRule


def _sync_status(record):
    today = date.today()
    if record.status != ComplianceRecord.Status.COMPLIANT:
        if record.expiry_date and record.expiry_date < today:
            record.status = ComplianceRecord.Status.EXPIRED
        elif record.due_date < today:
            record.status = ComplianceRecord.Status.OVERDUE
        elif record.status not in (ComplianceRecord.Status.PENDING,):
            record.status = ComplianceRecord.Status.PENDING


@industrialist_required
def my_compliance(request):
    qs = ComplianceRecord.objects.filter(industrial_unit__owner=request.user).select_related('industrial_unit', 'compliance_rule')
    for r in qs:
        old = r.status
        _sync_status(r)
        if old != r.status:
            r.save(update_fields=['status', 'updated_at'])
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
    upcoming = qs.filter(due_date__gte=date.today()).order_by('due_date')[:10]
    return render(request, 'compliance/my_compliance.html', {'records': qs, 'status': status, 'statuses': ComplianceRecord.Status.choices, 'upcoming': upcoming})


@industrialist_required
def create_record(request):
    form = ComplianceRecordForm(request.POST or None)
    form.fields['compliance_rule'].queryset = ComplianceRule.objects.filter(is_active=True)
    # limit units to owner - need to set queryset dynamically; easier to add field manually
    from django import forms as djforms
    form.fields['industrial_unit'] = djforms.ModelChoiceField(queryset=IndustrialUnit.objects.filter(owner=request.user), widget=djforms.Select(attrs={'class': 'form-select'}))
    form.order_fields(['industrial_unit', 'compliance_rule', 'due_date', 'expiry_date', 'certificate_number', 'status', 'remarks'])
    if request.method == 'POST' and form.is_valid():
        rec = form.save(commit=False)
        if rec.industrial_unit.owner != request.user:
            messages.error(request, 'Invalid industrial unit.')
            return redirect('compliance:my_compliance')
        _sync_status(rec)
        rec.save()
        messages.success(request, 'Compliance record added.')
        return redirect('compliance:my_compliance')
    return render(request, 'compliance/record_form.html', {'form': form, 'title': 'Add Compliance Record'})


@industrialist_required
def renew_record(request, pk):
    rec = get_object_or_404(ComplianceRecord, pk=pk, industrial_unit__owner=request.user)
    if request.method == 'POST':
        rec.status = ComplianceRecord.Status.COMPLIANT
        rec.last_renewed_at = date.today()
        # extend due date by a year as simple demo
        try:
            rec.due_date = rec.due_date.replace(year=rec.due_date.year + 1)
        except ValueError:
            rec.due_date = rec.due_date.replace(month=2, day=28, year=rec.due_date.year + 1)
        rec.save()
        messages.success(request, 'Compliance record marked renewed.')
        return redirect('compliance:my_compliance')
    return render(request, 'compliance/renew_confirm.html', {'record': rec})


@admin_required
def admin_rules(request):
    rules = ComplianceRule.objects.select_related('department').all()
    form = ComplianceRuleForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Compliance rule saved.')
        return redirect('compliance:admin_rules')
    return render(request, 'compliance/admin_rules.html', {'rules': rules, 'form': form})
