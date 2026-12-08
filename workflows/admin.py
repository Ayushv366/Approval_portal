from django.contrib import admin
from .models import DepartmentalReview

@admin.register(DepartmentalReview)
class DepartmentalReviewAdmin(admin.ModelAdmin):
    list_display = ('application', 'department', 'assigned_officer', 'status', 'due_date', 'updated_at')
    list_filter = ('status', 'department')
    search_fields = ('application__application_number',)