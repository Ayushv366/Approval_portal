from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import admin_required
from .forms import DepartmentForm
from .models import Department


@admin_required
def list_view(request):
    departments = Department.objects.all()
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department saved.')
        return redirect('departments:list')
    return render(request, 'departments/list.html', {'departments': departments, 'form': form})


@admin_required
def edit(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=dept)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department updated.')
        return redirect('departments:list')
    return render(request, 'departments/edit.html', {'form': form, 'department': dept})
