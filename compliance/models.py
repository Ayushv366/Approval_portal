from django.db import models


class ComplianceRule(models.Model):
    class Severity(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        CRITICAL = 'critical', 'Critical'

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    department = models.ForeignKey('departments.Department', on_delete=models.SET_NULL, null=True, blank=True)
    category = models.CharField(max_length=100, blank=True)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class ComplianceRecord(models.Model):
    class Status(models.TextChoices):
        COMPLIANT = 'compliant', 'Compliant'
        PENDING = 'pending', 'Pending'
        OVERDUE = 'overdue', 'Overdue'
        EXPIRED = 'expired', 'Expired'

    industrial_unit = models.ForeignKey('industries.IndustrialUnit', on_delete=models.CASCADE, related_name='compliance_records')
    compliance_rule = models.ForeignKey(ComplianceRule, on_delete=models.PROTECT, related_name='records')
    due_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    certificate_number = models.CharField(max_length=100, blank=True)
    remarks = models.TextField(blank=True)
    last_renewed_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['due_date']

    def __str__(self):
        return f"{self.industrial_unit.name} - {self.compliance_rule.title}"
