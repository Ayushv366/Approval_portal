from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import industrialist_required
from .forms import IndustrialUnitForm
from .models import IndustrialUnit


@industrialist_required
def list_view(request):
    units = IndustrialUnit.objects.filter(owner=request.user)
    q = request.GET.get('q', '').strip()
    if q:
        units = units.filter(name__icontains=q)
    return render(request, 'industries/list.html', {'units': units, 'q': q})


@industrialist_required
def create(request):
    form = IndustrialUnitForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        unit = form.save(commit=False)
        unit.owner = request.user
        unit.save()
        messages.success(request, 'Industrial unit registered successfully.')
        return redirect('industries:list')
    return render(request, 'industries/form.html', {'form': form, 'title': 'Register Industrial Unit'})


@industrialist_required
def edit(request, pk):
    unit = get_object_or_404(IndustrialUnit, pk=pk, owner=request.user)
    form = IndustrialUnitForm(request.POST or None, instance=unit)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Industrial unit updated.')
        return redirect('industries:list')
    return render(request, 'industries/form.html', {'form': form, 'title': 'Edit Industrial Unit', 'unit': unit})


@industrialist_required
def detail(request, pk):
    unit = get_object_or_404(IndustrialUnit, pk=pk, owner=request.user)
    applications = unit.applications.select_related('approval_type').order_by('-created_at')[:10]
    return render(request, 'industries/detail.html', {'unit': unit, 'applications': applications})
