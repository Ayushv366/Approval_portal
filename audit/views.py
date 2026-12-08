from django.core.paginator import Paginator
from django.shortcuts import render

from accounts.decorators import admin_required
from .models import AuditLog


@admin_required
def list_view(request):
    qs = AuditLog.objects.select_related('actor').all()
    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(action__icontains=q)
    paginator = Paginator(qs, 25)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'audit/list.html', {'page_obj': page_obj, 'q': q})
