from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from .decorators import admin_required, industrialist_required, inspector_required, officer_required
from .forms import AdminUserForm, LoginForm, ProfileForm, RegistrationForm
from .models import User


def home(request):
    context = {
        'stats': {
            'applications': _safe_count('approvals.Application'),
            'businesses': _safe_count('industries.IndustrialUnit'),
            'departments': _safe_count('departments.Department'),
            'approvals': _safe_count('approvals.ApprovalType'),
        }
    }
    return render(request, 'accounts/home.html', context)


def _safe_count(model_path):
    try:
        app_label, model_name = model_path.split('.')
        from django.apps import apps
        model = apps.get_model(app_label, model_name)
        return model.objects.count()
    except Exception:
        return 0


class RoleLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse('accounts:dashboard_redirect')


def register(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data['email'].lower()
        user.role = User.Roles.INDUSTRIALIST
        user.is_active = True
        user.email_verified = False
        user.save()
        _send_verification_email(request, user)
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(request, 'Account created. Please check your email to verify your address.')
        return redirect('accounts:dashboard_redirect')
    return render(request, 'accounts/register.html', {'form': form})


def _send_verification_email(request, user):
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    verify_url = request.build_absolute_uri(reverse('accounts:verify_email', args=[uid, token]))
    subject = 'Verify your Industrial Portal email'
    message = render_to_string('accounts/emails/verify_email.txt', {'user': user, 'verify_url': verify_url})
    try:
        send_mail(subject, message, None, [user.email], fail_silently=True)
    except Exception:
        pass


@login_required
def resend_verification(request):
    if request.user.email_verified:
        messages.info(request, 'Your email is already verified.')
        return redirect('accounts:dashboard_redirect')
    _send_verification_email(request, request.user)
    messages.success(request, 'Verification email sent.')
    return redirect('accounts:dashboard_redirect')


def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except Exception:
        user = None
    if user and default_token_generator.check_token(user, token):
        user.email_verified = True
        user.save(update_fields=['email_verified'])
        messages.success(request, 'Email verified successfully.')
        if request.user.is_authenticated:
            return redirect('accounts:dashboard_redirect')
        return redirect('accounts:login')
    messages.error(request, 'Verification link is invalid or expired.')
    return redirect('accounts:login')


@login_required
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been signed out.')
        return redirect('accounts:login')
    return render(request, 'accounts/logout_confirm.html')


@login_required
def dashboard_redirect(request):
    role = request.user.role
    if role == User.Roles.INDUSTRIALIST:
        return redirect('accounts:industrialist_dashboard')
    if role == User.Roles.OFFICER:
        return redirect('accounts:officer_dashboard')
    if role == User.Roles.INSPECTOR:
        return redirect('accounts:inspector_dashboard')
    if role == User.Roles.ADMIN:
        return redirect('accounts:admin_dashboard')
    return redirect('accounts:home')


@industrialist_required
def industrialist_dashboard(request):
    ctx = _industrialist_context(request.user)
    return render(request, 'accounts/dashboards/industrialist.html', ctx)


def _industrialist_context(user):
    ctx = {
        'total_applications': 0, 'pending_applications': 0, 'approved_applications': 0, 'rejected_applications': 0,
        'upcoming_deadlines': [], 'recent_applications': [], 'recommended_schemes': [], 'industrial_units': [],
    }
    try:
        from approvals.models import Application
        qs = Application.objects.filter(applicant=user)
        ctx['total_applications'] = qs.count()
        ctx['pending_applications'] = qs.filter(status__in=['submitted', 'under_review', 'pending']).count()
        ctx['approved_applications'] = qs.filter(status='approved').count()
        ctx['rejected_applications'] = qs.filter(status='rejected').count()
        ctx['recent_applications'] = qs.select_related('approval_type', 'industrial_unit').order_by('-created_at')[:5]
    except Exception:
        pass
    try:
        from industries.models import IndustrialUnit
        ctx['industrial_units'] = IndustrialUnit.objects.filter(owner=user)[:5]
    except Exception:
        pass
    try:
        from compliance.models import ComplianceRecord
        from django.utils import timezone
        ctx['upcoming_deadlines'] = ComplianceRecord.objects.filter(
            industrial_unit__owner=user, due_date__gte=timezone.now().date()
        ).order_by('due_date')[:5]
    except Exception:
        pass
    try:
        from schemes.models import GovernmentScheme
        ctx['recommended_schemes'] = GovernmentScheme.objects.filter(is_active=True)[:3]
    except Exception:
        pass
    return ctx


@officer_required
def officer_dashboard(request):
    ctx = {
        'assigned_applications': [], 'pending_verification': 0, 'awaiting_action': 0,
        'overdue_applications': 0, 'total_assigned': 0,
    }
    try:
        from workflows.models import DepartmentalReview
        from django.utils import timezone
        dept = getattr(request.user.profile, 'department', None)
        qs = DepartmentalReview.objects.all()
        if dept:
            qs = qs.filter(department=dept)
        ctx['total_assigned'] = qs.count()
        ctx['pending_verification'] = qs.filter(status__in=['pending', 'not_started']).count()
        ctx['awaiting_action'] = qs.filter(status__in=['pending', 'under_review', 'changes_requested']).count()
        ctx['overdue_applications'] = qs.filter(due_date__lt=timezone.now().date(), status__in=['pending', 'under_review', 'not_started']).count()
        ctx['assigned_applications'] = qs.select_related('application', 'application__applicant', 'department').order_by('-updated_at')[:10]
    except Exception:
        pass
    return render(request, 'accounts/dashboards/officer.html', ctx)


@inspector_required
def inspector_dashboard(request):
    ctx = {'assigned_inspections': [], 'upcoming_inspections': 0, 'completed_inspections': 0, 'total_inspections': 0}
    try:
        from inspections.models import Inspection
        from django.utils import timezone
        qs = Inspection.objects.filter(inspector=request.user)
        ctx['total_inspections'] = qs.count()
        ctx['upcoming_inspections'] = qs.filter(status='scheduled', scheduled_date__gte=timezone.now().date()).count()
        ctx['completed_inspections'] = qs.filter(status='completed').count()
        ctx['assigned_inspections'] = qs.select_related('industrial_unit', 'application').order_by('-scheduled_date')[:10]
    except Exception:
        pass
    return render(request, 'accounts/dashboards/inspector.html', ctx)


@admin_required
def admin_dashboard(request):
    ctx = {
        'total_businesses': 0, 'total_applications': 0, 'pending_actions': 0,
        'approval_rate': 0, 'recent_audit_logs': [],
    }
    try:
        from industries.models import IndustrialUnit
        ctx['total_businesses'] = IndustrialUnit.objects.count()
    except Exception:
        pass
    try:
        from approvals.models import Application
        total = Application.objects.count()
        approved = Application.objects.filter(status='approved').count()
        ctx['total_applications'] = total
        ctx['approval_rate'] = round((approved / total) * 100) if total else 0
        ctx['pending_actions'] = Application.objects.filter(status__in=['submitted', 'under_review', 'pending']).count()
    except Exception:
        pass
    try:
        from audit.models import AuditLog
        ctx['recent_audit_logs'] = AuditLog.objects.select_related('actor').order_by('-created_at')[:8]
    except Exception:
        pass
    return render(request, 'accounts/dashboards/admin.html', ctx)


@login_required
def profile(request):
    profile_obj = request.user.profile
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile_obj, user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})


@admin_required
def admin_users(request):
    users = User.objects.select_related('profile').order_by('-date_joined')
    return render(request, 'accounts/admin_users.html', {
        'users': users,
        'page_title': 'User Management',
    })


@admin_required
def admin_user_edit(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    form = AdminUserForm(request.POST or None, instance=user_obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'User updated.')
        return redirect('accounts:admin_users')
    return render(request, 'accounts/admin_user_edit.html', {'form': form, 'user_obj': user_obj})
