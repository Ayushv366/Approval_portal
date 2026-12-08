from django.contrib import admin
from .models import Inspection, InspectionPhoto

class InspectionPhotoInline(admin.TabularInline):
    model = InspectionPhoto
    extra = 0

@admin.register(Inspection)
class InspectionAdmin(admin.ModelAdmin):
    list_display = ('inspection_number', 'industrial_unit', 'inspector', 'scheduled_date', 'status', 'recommendation')
    list_filter = ('status', 'inspection_type')
    inlines = [InspectionPhotoInline]
