from django.contrib import admin
from .models import ComplianceRecord, ComplianceRule

@admin.register(ComplianceRule)
class ComplianceRuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'department', 'category', 'severity', 'is_active')

@admin.register(ComplianceRecord)
class ComplianceRecordAdmin(admin.ModelAdmin):
    list_display = ('industrial_unit', 'compliance_rule', 'due_date', 'status')
    list_filter = ('status', 'compliance_rule__severity')
