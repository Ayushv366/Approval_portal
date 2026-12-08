from django import forms
from .models import Grievance, GrievanceMessage


class GrievanceForm(forms.ModelForm):
    class Meta:
        model = Grievance
        fields = ('category', 'subject', 'description', 'assigned_department', 'priority')
        widgets = {
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Application Delay'}),
            'subject': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'assigned_department': forms.Select(attrs={'class': 'form-select'}),
            'priority': forms.Select(attrs={'class': 'form-select'}),
        }


class GrievanceMessageForm(forms.ModelForm):
    class Meta:
        model = GrievanceMessage
        fields = ('message',)
        widgets = {'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Write a message...'})}
