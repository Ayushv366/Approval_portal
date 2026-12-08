from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            if request.user.is_superuser or request.user.role in roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'You do not have permission to access that page.')
            return redirect('accounts:dashboard_redirect')
        return _wrapped
    return decorator


industrialist_required = role_required('industrialist')
officer_required = role_required('officer')
inspector_required = role_required('inspector')
admin_required = role_required('admin')
