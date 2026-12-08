from django.conf import settings
from django.db import models


class Inspection(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'Scheduled'
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    class Type(models.TextChoices):
        ROUTINE = 'routine', 'Routine'
        FOLLOW_UP = 'follow_up', 'Follow-up'
        COMPLAINT = 'complaint_based', 'Complaint-based'
        RENEWAL = 'renewal', 'Renewal'

    class Recommendation(models.TextChoices):
        COMPLIANT = 'compliant', 'Compliant'
        NON_COMPLIANT = 'non_compliant', 'Non-compliant'
        IMPROVEMENT = 'improvement_needed', 'Improvement Needed'

    inspection_number = models.CharField(max_length=30, unique=True, blank=True)
    industrial_unit = models.ForeignKey('industries.IndustrialUnit', on_delete=models.CASCADE, related_name='inspections')
    application = models.ForeignKey('approvals.Application', on_delete=models.SET_NULL, null=True, blank=True, related_name='inspections')
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='inspections')
    scheduled_date = models.DateField()
    completed_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    inspection_type = models.CharField(max_length=20, choices=Type.choices, default=Type.ROUTINE)
    checklist = models.JSONField(default=list, blank=True)  # [{item, compliant, remarks}]
    findings = models.TextField(blank=True)
    remarks = models.TextField(blank=True)
    recommendation = models.CharField(max_length=30, choices=Recommendation.choices, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-scheduled_date', '-created_at']

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.inspection_number:
            self.inspection_number = f"INS-{self.pk:05d}"
            super().save(update_fields=['inspection_number'])

    def __str__(self):
        return self.inspection_number


class InspectionPhoto(models.Model):
    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='inspections/%Y/%m/')
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
