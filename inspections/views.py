from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import inspector_required
from .forms import InspectionReportForm
from .models import Inspection, InspectionPhoto


@inspector_required
def list_view(request):
    qs = Inspection.objects.filter(inspector=request.user).select_related('industrial_unit', 'application')
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
    return render(request, 'inspections/list.html', {'inspections': qs, 'status': status, 'statuses': Inspection.Status.choices})


@inspector_required
def detail(request, pk):
    inspection = get_object_or_404(Inspection.objects.select_related('industrial_unit', 'application', 'inspector'), pk=pk, inspector=request.user)
    if request.method == 'POST':
        form = InspectionReportForm(request.POST, instance=inspection)
        if form.is_valid():
            obj = form.save(commit=False)
            # parse checklist
            raw = form.cleaned_data.get('checklist_items', '')
            checklist = []
            for line in raw.splitlines():
                line = line.strip()
                if not line:
                    continue
                if '|' in line:
                    item, val = [p.strip() for p in line.split('|', 1)]
                    compliant = val.lower() not in ('no', 'false', '0', 'non-compliant')
                else:
                    item, compliant = line, True
                checklist.append({'item': item, 'compliant': compliant})
            if checklist:
                obj.checklist = checklist
            if obj.status == Inspection.Status.COMPLETED and not obj.completed_date:
                obj.completed_date = timezone.now().date()
            obj.save()
            for f in request.FILES.getlist('photos'):
                InspectionPhoto.objects.create(inspection=obj, image=f)
            messages.success(request, 'Inspection report updated.')
            return redirect('inspections:detail', pk=obj.pk)
    else:
        initial = {'checklist_items': '\n'.join([f"{c.get('item','')} | {'yes' if c.get('compliant', True) else 'no'}" for c in inspection.checklist])}
        form = InspectionReportForm(instance=inspection, initial=initial)
    return render(request, 'inspections/detail.html', {'inspection': inspection, 'form': form})
