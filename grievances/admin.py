from django.contrib import admin
from .models import Grievance, GrievanceAttachment, GrievanceMessage

class GrievanceMessageInline(admin.TabularInline):
    model = GrievanceMessage
    extra = 0

@admin.register(Grievance)
class GrievanceAdmin(admin.ModelAdmin):
    list_display = ('ticket_number', 'submitted_by', 'category', 'assigned_department', 'status', 'priority')
    list_filter = ('status', 'priority')
    inlines = [GrievanceMessageInline]
