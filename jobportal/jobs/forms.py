# jobs/forms.py
from django import forms
from .models import Job, JobApplication

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            'title', 'company', 'location', 'description', 
            'job_type', 'experience', 'salary_min', 'salary_max',
            'skills_required', 'deadline'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 6}),
            'skills_required': forms.TextInput(attrs={'placeholder': 'Python, Django, SQL, JavaScript'}),
            'deadline': forms.DateInput(attrs={'type': 'date'}),
        }


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = ['resume', 'cover_letter']
        widgets = {
            'cover_letter': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Why are you a good fit for this role?'}),
        }