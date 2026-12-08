from django.conf import settings
from django.db import models


class DepartmentalReview(models.Model):
    class Status(models.TextChoices):
        NOT_STARTED = 'not_started', 'Not Started'
        PENDING = 'pending', 'Pending'
        UNDER_REVIEW = 'under_review', 'Under Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        CHANGES_REQUESTED = 'changes_requested', 'Changes Requested'

    application = models.ForeignKey('approvals.Application', on_delete=models.CASCADE, related_name='departmental_reviews')
    department = models.ForeignKey('departments.Department', on_delete=models.PROTECT, related_name='reviews')
    assigned_officer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_reviews'
    )
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.NOT_STARTED)
    remarks = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['department__name']
        unique_together = [('application', 'department')]

    def __str__(self):
        return f"{self.application.application_number} - {self.department.name} ({self.get_status_display()})"
