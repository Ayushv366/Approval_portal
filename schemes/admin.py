from django.contrib import admin
from .models import GovernmentScheme

@admin.register(GovernmentScheme)
class GovernmentSchemeAdmin(admin.ModelAdmin):
    list_display = ('name', 'issuing_department', 'category', 'is_demo', 'is_active')
    list_filter = ('category', 'is_demo', 'is_active')
    search_fields = ('name', 'issuing_department')
