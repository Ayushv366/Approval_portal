from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required, industrialist_required
from .models import GovernmentScheme


def _filter_schemes(request, qs):
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    industry = request.GET.get('industry', '').strip()
    size = request.GET.get('size', '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(issuing_department__icontains=q) | Q(eligibility_criteria__icontains=q))
    if category:
        qs = qs.filter(category=category)
    if industry:
        qs = qs.filter(Q(target_industry__icontains=industry) | Q(target_industry__iexact='All') | Q(target_industry=''))
    if size:
        qs = qs.filter(Q(target_business_size__icontains=size) | Q(target_business_size__iexact='All') | Q(target_business_size=''))
    return qs, q, category, industry, size


def public_list(request):
    qs, q, category, industry, size = _filter_schemes(request, GovernmentScheme.objects.filter(is_active=True))
    return render(request, 'schemes/public_list.html', {
        'schemes': qs, 'q': q, 'category': category, 'industry': industry, 'size': size,
        'categories': GovernmentScheme.Category.choices,
    })


@industrialist_required
def list_view(request):
    qs, q, category, industry, size = _filter_schemes(request, GovernmentScheme.objects.filter(is_active=True))
    return render(request, 'schemes/list.html', {
        'schemes': qs, 'q': q, 'category': category, 'industry': industry, 'size': size,
        'categories': GovernmentScheme.Category.choices,
    })


@login_required
def detail(request, pk):
    scheme = get_object_or_404(GovernmentScheme, pk=pk, is_active=True)
    template = 'schemes/detail.html'
    return render(request, template, {'scheme': scheme})


@admin_required
def admin_list(request):
    if request.method == 'POST':
        # quick create
        GovernmentScheme.objects.create(
            name=request.POST.get('name', '').strip(),
            issuing_department=request.POST.get('issuing_department', '').strip(),
            category=request.POST.get('category', 'subsidy'),
            financial_benefits=request.POST.get('financial_benefits', '').strip(),
            eligibility_criteria=request.POST.get('eligibility_criteria', '').strip(),
            required_documents=request.POST.get('required_documents', '').strip(),
            target_industry=request.POST.get('target_industry', '').strip(),
            target_business_size=request.POST.get('target_business_size', '').strip(),
            official_link=request.POST.get('official_link', '').strip(),
            is_demo=True,
            is_active=True,
        )
        messages.success(request, 'Scheme added.')
        return redirect('schemes:admin_list')
    schemes = GovernmentScheme.objects.all()
    return render(request, 'schemes/admin_list.html', {'schemes': schemes, 'categories': GovernmentScheme.Category.choices})
