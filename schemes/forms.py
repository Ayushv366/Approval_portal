from django import forms

from .models import GovernmentScheme


class GovernmentSchemeForm(forms.ModelForm):
    class Meta:
        model = GovernmentScheme
        fields = (
            'name',
            'issuing_department',
            'category',
            'financial_benefits',
            'eligibility_criteria',
            'required_documents',
            'target_industry',
            'target_business_size',
            'official_link',
        )
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'issuing_department': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'financial_benefits': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'eligibility_criteria': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'required_documents': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'target_industry': forms.TextInput(attrs={'class': 'form-control'}),
            'target_business_size': forms.TextInput(attrs={'class': 'form-control'}),
            'official_link': forms.URLInput(attrs={'class': 'form-control'}),
        }
