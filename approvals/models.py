from django.conf import settings
from django.db import models
from django.utils import timezone


class ApprovalType(models.Model):
    name = models.CharField(max_length=200)
    department = models.ForeignKey('departments.Department', on_delete=models.PROTECT, related_name='approval_types')
    description = models.TextField()
    eligibility_criteria = models.TextField(blank=True)
    required_documents = models.JSONField(default=list, blank=True)
    estimated_processing_days = models.PositiveIntegerField(default=30)
    application_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    instructions = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    # departments involved in parallel workflow
    workflow_departments = models.ManyToManyField('departments.Department', blank=True, related_name='workflow_approval_types')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Application(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        SUBMITTED = 'submitted', 'Submitted'
        UNDER_REVIEW = 'under_review', 'Under Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        CHANGES_REQUESTED = 'changes_requested', 'Changes Requested'

    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    industrial_unit = models.ForeignKey('industries.IndustrialUnit', on_delete=models.PROTECT, related_name='applications')
    approval_type = models.ForeignKey(ApprovalType, on_delete=models.PROTECT, related_name='applications')
    application_number = models.CharField(max_length=30, unique=True, blank=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.DRAFT)
    form_data = models.JSONField(default=dict, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.application_number or f"Draft-{self.pk}"

    def save(self, *args, **kwargs):
        creating = self.pk is None
        super().save(*args, **kwargs)
        if not self.application_number:
            self.application_number = f"APP-{timezone.now().strftime('%Y%m')}-{self.pk:05d}"
            super().save(update_fields=['application_number'])

    def recompute_status(self):
        reviews = list(self.departmental_reviews.all())
        if not reviews:
            return
        statuses = [r.status for r in reviews]
        if any(s == 'rejected' for s in statuses):
            new_status = self.Status.REJECTED
        elif any(s == 'changes_requested' for s in statuses):
            new_status = self.Status.CHANGES_REQUESTED
        elif all(s == 'approved' for s in statuses):
            new_status = self.Status.APPROVED
        elif any(s in ('pending', 'under_review', 'not_started') for s in statuses):
            new_status = self.Status.UNDER_REVIEW
        else:
            new_status = self.Status.UNDER_REVIEW
        if self.status != new_status:
            self.status = new_status
            if new_status in (self.Status.APPROVED, self.Status.REJECTED):
                self.decided_at = timezone.now()
            self.save(update_fields=['status', 'decided_at', 'updated_at'])


class ApplicationDocument(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='documents')
    document_name = models.CharField(max_length=200)
    file = models.FileField(upload_to='applications/%Y/%m/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return self.document_name


class ApplicationHistory(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=100)
    description = models.TextField()
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.application} - {self.action}"
