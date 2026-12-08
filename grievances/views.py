from django.contrib import messages
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required, industrialist_required
from .forms import GrievanceForm, GrievanceMessageForm
from .models import Grievance, GrievanceAttachment, GrievanceMessage


@industrialist_required
def my_grievances(request):
    qs = Grievance.objects.filter(submitted_by=request.user).select_related('assigned_department')
    return render(request, 'grievances/my_grievances.html', {'grievances': qs})


@industrialist_required
def create(request):
    form = GrievanceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        g = form.save(commit=False)
        g.submitted_by = request.user
        g.save()
        for f in request.FILES.getlist('attachments'):
            GrievanceAttachment.objects.create(grievance=g, file=f)
        messages.success(request, f'Grievance submitted. Ticket: {g.ticket_number}')
        return redirect('grievances:detail', pk=g.pk)
    return render(request, 'grievances/form.html', {'form': form})


@industrialist_required
def detail(request, pk):
    messages_query = GrievanceMessage.objects.select_related('sender__profile')
    g = get_object_or_404(
        Grievance.objects.select_related('assigned_department')
        .prefetch_related(Prefetch('messages', queryset=messages_query)),
        pk=pk, submitted_by=request.user,
    )
    form = GrievanceMessageForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        msg = form.save(commit=False)
        msg.grievance = g
        msg.sender = request.user
        msg.save()
        messages.success(request, 'Message sent.')
        return redirect('grievances:detail', pk=g.pk)
    return render(request, 'grievances/detail.html', {'grievance': g, 'form': form})


@admin_required
def admin_list(request):
    qs = Grievance.objects.select_related('submitted_by', 'assigned_department').all()
    status = request.GET.get('status', '').strip()
    if status:
        qs = qs.filter(status=status)
    return render(request, 'grievances/admin_list.html', {'grievances': qs, 'status': status, 'statuses': Grievance.Status.choices})


@admin_required
def admin_detail(request, pk):
    messages_query = GrievanceMessage.objects.select_related('sender__profile')
    g = get_object_or_404(
        Grievance.objects.select_related('submitted_by', 'assigned_department')
        .prefetch_related(Prefetch('messages', queryset=messages_query)),
        pk=pk,
    )
    form = GrievanceMessageForm(request.POST or None)
    if request.method == 'POST':
        if 'message' in request.POST:
            form = GrievanceMessageForm(request.POST)
            if form.is_valid():
                msg = form.save(commit=False)
                msg.grievance = g
                msg.sender = request.user
                msg.save()
                messages.success(request, 'Reply sent.')
                return redirect('grievances:admin_detail', pk=g.pk)
        if 'status' in request.POST:
            new_status = request.POST.get('status')
            if new_status in dict(Grievance.Status.choices):
                g.status = new_status
                g.resolution_remarks = request.POST.get('resolution_remarks', g.resolution_remarks)
                g.save()
                messages.success(request, 'Grievance status updated.')
                return redirect('grievances:admin_detail', pk=g.pk)
            messages.error(request, 'Invalid grievance status.')
    return render(request, 'grievances/admin_detail.html', {'grievance': g, 'form': form, 'statuses': Grievance.Status.choices})
