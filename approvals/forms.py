from django import forms
from industries.models import IndustrialUnit
from .models import Application, ApprovalType
from departments.models import Department


class ApplicationStep1Form(forms.Form):
    industrial_unit = forms.ModelChoiceField(queryset=IndustrialUnit.objects.none(), widget=forms.Select(attrs={'class': 'form-select'}))
    approval_type = forms.ModelChoiceField(queryset=ApprovalType.objects.filter(is_active=True), widget=forms.Select(attrs={'class': 'form-select'}))

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['industrial_unit'].queryset = IndustrialUnit.objects.filter(owner=user, status='active')


class ApplicationStep2Form(forms.Form):
    project_description = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}), label='Project / application description')
    proposed_activity = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}), label='Proposed activity')
    commencement_date = forms.DateField(required=False, widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}))
    additional_details = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3}))


class ApplicationStep3Form(forms.Form):
    document_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Document name'}))
    document_file = forms.FileField(required=False, widget=forms.ClearableFileInput(attrs={'class': 'form-control'}))


class OfficerReviewForm(forms.Form):
    ACTION_CHOICES = [
        ('under_review', 'Mark Under Review'),
        ('approved', 'Approve'),
        ('rejected', 'Reject'),
        ('changes_requested', 'Request Changes'),
    ]
    action = forms.ChoiceField(choices=ACTION_CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    remarks = forms.CharField(widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}), required=False)

    def clean(self):
        cleaned = super().clean()
        action = cleaned.get('action')
        remarks = (cleaned.get('remarks') or '').strip()
        if action in ('rejected', 'changes_requested') and not remarks:
            self.add_error('remarks', 'Remarks are required when rejecting or requesting changes.')
        cleaned['remarks'] = remarks
        return cleaned


class ApprovalTypeForm(forms.ModelForm):
    required_documents_text = forms.CharField(required=False, widget=forms.Textarea(attrs={'class':'form-control','rows':3}), help_text='One document per line')

    class Meta:
        model = ApprovalType
        fields = ('name','department','description','eligibility_criteria','estimated_processing_days','application_fee','instructions','is_active','workflow_departments')
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'department': forms.Select(attrs={'class':'form-select'}),
            'description': forms.Textarea(attrs={'class':'form-control','rows':3}),
            'eligibility_criteria': forms.Textarea(attrs={'class':'form-control','rows':3}),
            'estimated_processing_days': forms.NumberInput(attrs={'class':'form-control'}),
            'application_fee': forms.NumberInput(attrs={'class':'form-control','step':'0.01'}),
            'instructions': forms.Textarea(attrs={'class':'form-control','rows':3}),
            'is_active': forms.CheckboxInput(attrs={'class':'form-check-input'}),
            'workflow_departments': forms.SelectMultiple(attrs={'class':'form-select','size':'5'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['workflow_departments'].queryset = Department.objects.filter(is_active=True)
        if self.instance and self.instance.pk:
            self.fields['required_documents_text'].initial = '\n'.join(self.instance.required_documents or [])

    def save(self, commit=True):
        obj = super().save(commit=False)
        raw = self.cleaned_data.get('required_documents_text','')
        obj.required_documents = [l.strip() for l in raw.splitlines() if l.strip()]
        if commit:
            obj.save()
            self.save_m2m()
        return obj
