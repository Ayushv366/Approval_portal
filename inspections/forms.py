from django import forms
from .models import Inspection


class InspectionReportForm(forms.ModelForm):
    checklist_items = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'One item per line. Use "| no" for non-compliant, e.g. Fire extinguisher present | yes'}))

    class Meta:
        model = Inspection
        fields = ('status', 'completed_date', 'findings', 'remarks', 'recommendation')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'completed_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'findings': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'recommendation': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean(self):
        cleaned = super().clean()
        status = cleaned.get('status')
        if status == Inspection.Status.COMPLETED:
            if not cleaned.get('findings'):
                self.add_error('findings', 'Findings are required when completing inspection.')
            if not cleaned.get('recommendation'):
                self.add_error('recommendation', 'Recommendation is required when completing inspection.')
        return cleaned
