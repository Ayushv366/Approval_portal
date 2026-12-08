from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import admin_required, industrialist_required, officer_required
from audit.utils import log_action
from industries.models import IndustrialUnit
from notifications.utils import notify, send_notification_email
from workflows.models import DepartmentalReview
from .forms import ApplicationStep1Form, ApplicationStep2Form, ApprovalTypeForm, OfficerReviewForm
from .models import Application, ApplicationDocument, ApplicationHistory, ApprovalType


@industrialist_required
def catalogue(request):
    qs = ApprovalType.objects.filter(is_active=True).select_related('department')
    q = request.GET.get('q', '').strip()
    dept = request.GET.get('department', '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(department__name__icontains=q))
    if dept:
        qs = qs.filter(department__name__icontains=dept)
    departments = ApprovalType.objects.filter(is_active=True).values_list('department__name', flat=True).distinct()
    return render(request, 'approvals/catalogue.html', {'approvals': qs, 'q': q, 'dept': dept, 'departments': departments})


@industrialist_required
def catalogue_detail(request, pk):
    approval = get_object_or_404(ApprovalType.objects.select_related('department'), pk=pk, is_active=True)
    return render(request, 'approvals/catalogue_detail.html', {'approval': approval})


@industrialist_required
def my_applications(request):
    qs = Application.objects.filter(applicant=request.user).select_related('approval_type', 'industrial_unit')
    status = request.GET.get('status', '').strip()
    q = request.GET.get('q', '').strip()
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(application_number__icontains=q) | Q(approval_type__name__icontains=q) | Q(industrial_unit__name__icontains=q))
    return render(request, 'approvals/my_applications.html', {'applications': qs, 'status': status, 'q': q, 'statuses': Application.Status.choices})


@industrialist_required
def apply(request, approval_type_id=None):
    # Multi-step via ?step=1..4 and session-stored draft application id
    try:
        step = int(request.GET.get('step', '1'))
    except ValueError:
        messages.error(request, 'Invalid application step.')
        return redirect('approvals:catalogue')
    if step not in range(1, 5):
        messages.error(request, 'Invalid application step.')
        return redirect('approvals:catalogue')

    app_id = request.session.get('application_draft_id')
    application = Application.objects.filter(pk=app_id, applicant=request.user).select_related('approval_type', 'industrial_unit').first() if app_id else None

    if step == 1:
        initial = {}
        if approval_type_id:
            initial['approval_type'] = approval_type_id
        if application and application.status == Application.Status.DRAFT:
            initial['industrial_unit'] = application.industrial_unit_id
            initial['approval_type'] = application.approval_type_id
        form = ApplicationStep1Form(request.POST or None, user=request.user, initial=initial)
        if request.method == 'POST' and form.is_valid():
            unit = form.cleaned_data['industrial_unit']
            atype = form.cleaned_data['approval_type']
            if application and application.status == Application.Status.DRAFT:
                application.industrial_unit = unit
                application.approval_type = atype
                application.save()
            else:
                application = Application.objects.create(applicant=request.user, industrial_unit=unit, approval_type=atype, status=Application.Status.DRAFT)
                request.session['application_draft_id'] = application.pk
            _history(application, 'Draft created', 'Application draft initialized.', request.user)
            return redirect('/approvals/apply/?step=2')
        return render(request, 'approvals/apply_step1.html', {'form': form, 'step': 1})

    if not application or application.status != Application.Status.DRAFT:
        messages.warning(request, 'Start a new application first.')
        return redirect('approvals:catalogue')

    if step == 2:
        initial = application.form_data or {}
        form = ApplicationStep2Form(request.POST or None, initial=initial)
        if request.method == 'POST' and form.is_valid():
            application.form_data.update(form.cleaned_data)
            # store date as string
            if application.form_data.get('commencement_date'):
                application.form_data['commencement_date'] = str(application.form_data['commencement_date'])
            application.save(update_fields=['form_data', 'updated_at'])
            _history(application, 'Draft updated', 'Application details saved.', request.user)
            return redirect('/approvals/apply/?step=3')
        return render(request, 'approvals/apply_step2.html', {'form': form, 'step': 2, 'application': application})

    if step == 3:
        if request.method == 'POST':
            names = request.POST.getlist('document_name')
            files = request.FILES.getlist('document_file')
            uploaded = 0
            for name, f in zip(names, files):
                if f:
                    ApplicationDocument.objects.create(
                        application=application,
                        document_name=name.strip() or f.name,
                        file=f,
                        uploaded_by=request.user,
                    )
                    uploaded += 1
            if uploaded:
                _history(application, 'Documents uploaded', f'{uploaded} document(s) uploaded.', request.user)
                messages.success(request, f'{uploaded} document(s) uploaded.')
            # allow continuing even with no upload in demo? better require at least 0 but encourage; spec says upload documents step
            return redirect('/approvals/apply/?step=4')
        docs = application.documents.all()
        required_docs = application.approval_type.required_documents or []
        return render(request, 'approvals/apply_step3.html', {'step': 3, 'application': application, 'docs': docs, 'required_docs': required_docs})

    if step == 4:
        if request.method == 'POST':
            # basic validation
            if not application.form_data.get('project_description'):
                messages.error(request, 'Application details are incomplete.')
                return redirect('/approvals/apply/?step=2')
            application.status = Application.Status.SUBMITTED
            application.submitted_at = timezone.now()
            application.save(update_fields=['status', 'submitted_at', 'updated_at'])
            _create_departmental_reviews(application)
            application.recompute_status()
            _history(application, 'Submitted', 'Application submitted for departmental review.', request.user)
            log_action(request.user, 'Application submitted', application, f'{application.application_number} submitted.', request)
            notify(request.user, 'Application submitted', f'{application.application_number} was submitted for review.', 'success', f'/approvals/{application.pk}/')
            send_notification_email(request.user, f'Application submitted: {application.application_number}', f'Your application {application.application_number} has been submitted for departmental review.')
            request.session.pop('application_draft_id', None)
            messages.success(request, f'Application {application.application_number} submitted successfully.')
            return redirect('approvals:detail', pk=application.pk)
        docs = application.documents.all()
        return render(request, 'approvals/apply_step4.html', {'step': 4, 'application': application, 'docs': docs})

    return redirect('approvals:catalogue')


def _history(application, action, description, actor=None):
    ApplicationHistory.objects.create(application=application, action=action, description=description, actor=actor)


def _create_departmental_reviews(application):
    depts = list(application.approval_type.workflow_departments.filter(is_active=True))
    if not depts:
        depts = [application.approval_type.department]
    for dept in depts:
        DepartmentalReview.objects.get_or_create(
            application=application,
            department=dept,
            defaults={'status': DepartmentalReview.Status.PENDING},
        )


@industrialist_required
def detail(request, pk):
    application = get_object_or_404(
        Application.objects.select_related('approval_type', 'industrial_unit', 'applicant')
        .prefetch_related('departmental_reviews__department', 'departmental_reviews__assigned_officer', 'documents', 'history__actor'),
        pk=pk, applicant=request.user
    )
    return render(request, 'approvals/detail.html', {'application': application})


@officer_required
def officer_assigned(request):
    dept = getattr(request.user.profile, 'department', None)
    qs = DepartmentalReview.objects.select_related('application', 'application__approval_type', 'application__applicant', 'application__industrial_unit', 'department')
    if dept:
        qs = qs.filter(department=dept)
    elif not request.user.is_superuser:
        qs = qs.none()
    status = request.GET.get('status', '').strip()
    q = request.GET.get('q', '').strip()
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(Q(application__application_number__icontains=q) | Q(application__applicant__username__icontains=q) | Q(application__industrial_unit__name__icontains=q))
    return render(request, 'approvals/officer_assigned.html', {'reviews': qs.order_by('-updated_at'), 'status': status, 'q': q, 'statuses': DepartmentalReview.Status.choices})


@officer_required
def officer_review(request, pk):
    dept = getattr(request.user.profile, 'department', None)
    qs = DepartmentalReview.objects.select_related('application', 'application__approval_type', 'application__industrial_unit', 'application__applicant', 'department')
    review = get_object_or_404(qs, pk=pk)
    if not request.user.is_superuser and (not dept or review.department_id != dept.id):
        messages.error(request, 'You can only review applications assigned to your department.')
        return redirect('approvals:officer_assigned')

    form = OfficerReviewForm(request.POST or None, initial={'action': review.status if review.status in dict(OfficerReviewForm.ACTION_CHOICES) else 'under_review', 'remarks': review.remarks})
    if request.method == 'POST' and form.is_valid():
        action = form.cleaned_data['action']
        remarks = form.cleaned_data['remarks']
        review.status = action
        review.remarks = remarks
        review.assigned_officer = request.user
        if action in ('approved', 'rejected', 'changes_requested'):
            review.reviewed_at = timezone.now()
        review.save()
        _history(review.application, f'Department review: {review.get_status_display()}', f'{review.department.name}: {remarks or "No remarks."}', request.user)
        review.application.recompute_status()
        log_action(request.user, f'Review {review.get_status_display()}', review.application, f'{review.department.name}: {remarks}', request)
        notify(review.application.applicant, f'Application update: {review.application.application_number}', f'{review.department.name} marked your application as {review.get_status_display()}.', 'info', f'/approvals/{review.application.pk}/')
        send_notification_email(review.application.applicant, f'Application update: {review.application.application_number}', f'{review.department.name} updated your application status to {review.get_status_display()}. Remarks: {remarks or "None"}')
        messages.success(request, f'Review updated for {review.application.application_number}.')
        return redirect('approvals:officer_assigned')

    application = review.application
    application = Application.objects.select_related('approval_type', 'industrial_unit', 'applicant').prefetch_related('departmental_reviews__department', 'documents', 'history__actor').get(pk=application.pk)
    return render(request, 'approvals/officer_review.html', {'review': review, 'application': application, 'form': form})


@admin_required
def admin_catalogue(request):
    approvals = ApprovalType.objects.select_related('department').all()
    form = ApprovalTypeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Approval type saved.')
        return redirect('approvals:admin_catalogue')
    return render(request, 'approvals/admin_catalogue.html', {'approvals': approvals, 'form': form})


@admin_required
def admin_catalogue_edit(request, pk):
    obj = get_object_or_404(ApprovalType, pk=pk)
    form = ApprovalTypeForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Approval type updated.')
        return redirect('approvals:admin_catalogue')
    return render(request, 'approvals/admin_catalogue_edit.html', {'form': form, 'obj': obj})
