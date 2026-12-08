from django.db import models


class GovernmentScheme(models.Model):
    class Category(models.TextChoices):
        SUBSIDY = 'subsidy', 'Subsidy'
        MSME = 'msme_support', 'MSME Support'
        CAPITAL = 'capital_investment', 'Capital Investment'
        INTEREST = 'interest_subsidy', 'Interest Subsidy'
        EMPLOYMENT = 'employment_incentive', 'Employment Incentive'
        TECHNOLOGY = 'technology_modernization', 'Technology Modernization'

    name = models.CharField(max_length=250)
    issuing_department = models.CharField(max_length=200)
    category = models.CharField(max_length=40, choices=Category.choices, default=Category.SUBSIDY)
    financial_benefits = models.TextField()
    eligibility_criteria = models.TextField()
    required_documents = models.TextField(blank=True, help_text='One per line or comma-separated')
    application_deadline = models.DateField(null=True, blank=True)
    official_link = models.URLField(blank=True)
    target_industry = models.CharField(max_length=150, blank=True, help_text='e.g. Manufacturing, All')
    target_business_size = models.CharField(max_length=100, blank=True, help_text='e.g. MSME, Large, All')
    is_demo = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name
