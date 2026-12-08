from django.contrib import admin
from .models import IndustrialUnit

@admin.register(IndustrialUnit)
class IndustrialUnitAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'industry_category', 'state', 'district', 'status')
    list_filter = ('status', 'state', 'industry_category')
    search_fields = ('name', 'owner__username', 'gstin')
