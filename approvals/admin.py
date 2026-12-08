from django.contrib import admin
from .models import Application, ApplicationDocument, ApplicationHistory, ApprovalType

@admin.register(ApprovalType)
class ApprovalTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'application_fee', 'estimated_processing_days', 'is_active')
    list_filter = ('is_active', 'department')
    search_fields = ('name',)

class ApplicationDocumentInline(admin.TabularInline):
    model = ApplicationDocument
    extra = 0

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('application_number', 'applicant', 'approval_type', 'industrial_unit', 'status', 'created_at')
    list_filter = ('status', 'approval_type__department')
    search_fields = ('application_number', 'applicant__username')
    inlines = [ApplicationDocumentInline]
