from collections import Counter
from datetime import date

from django.db.models import Count
from django.shortcuts import render

from accounts.decorators import admin_required
from approvals.models import Application
from compliance.models import ComplianceRecord
from industries.models import IndustrialUnit
from workflows.models import DepartmentalReview


@admin_required
def dashboard(request):
    total_businesses = IndustrialUnit.objects.count()
    total_apps = Application.objects.count()
    approved = Application.objects.filter(status='approved').count()
    pending = Application.objects.filter(status__in=['submitted', 'under_review', 'changes_requested']).count()
    rejected = Application.objects.filter(status='rejected').count()
    approval_rate = round((approved / total_apps) * 100) if total_apps else 0
    overdue = ComplianceRecord.objects.filter(status__in=['overdue', 'expired']).count()

    # apps over time by month
    months = Counter()
    for dt in Application.objects.values_list('created_at', flat=True):
        if dt:
            months[dt.strftime('%Y-%m')] += 1
    month_labels = sorted(months.keys())[-6:]
    month_values = [months[m] for m in month_labels]

    # dept workload
    dept_counts = DepartmentalReview.objects.values('department__name').annotate(c=Count('id')).order_by('-c')
    dept_labels = [d['department__name'] for d in dept_counts]
    dept_values = [d['c'] for d in dept_counts]

    status_labels = ['Approved', 'Pending/Review', 'Rejected', 'Draft']
    status_values = [approved, pending, rejected, Application.objects.filter(status='draft').count()]

    context = {
        'total_businesses': total_businesses,
        'total_apps': total_apps,
        'approval_rate': approval_rate,
        'pending': pending,
        'overdue': overdue,
        'month_labels': month_labels,
        'month_values': month_values,
        'dept_labels': dept_labels,
        'dept_values': dept_values,
        'status_labels': status_labels,
        'status_values': status_values,
    }
    return render(request, 'analytics/dashboard.html', context)
