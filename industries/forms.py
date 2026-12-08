from django import forms
from .models import IndustrialUnit


class IndustrialUnitForm(forms.ModelForm):
    class Meta:
        model = IndustrialUnit
        exclude = ('owner', 'status', 'created_at', 'updated_at')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'business_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Private Limited'}),
            'industry_category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Automotive'}),
            'registered_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'district': forms.TextInput(attrs={'class': 'form-control'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control'}),
            'investment_amount': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
            'number_of_employees': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'land_details': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'contact_email': forms.EmailInput(attrs={'class': 'form-control'}),
            'gstin': forms.TextInput(attrs={'class': 'form-control'}),
            'pan': forms.TextInput(attrs={'class': 'form-control'}),
            'established_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
