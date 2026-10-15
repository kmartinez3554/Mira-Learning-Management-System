from django import forms

from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'section']

        widgets = {
            'name': forms.TextInput(attrs = {
                'class': 'form-control',
                'placeholder': 'Enter course name'
            }),
            'section': forms.TextInput(attrs = {
                'class': 'form-control',
                'placeholder': 'e.g. 101'
            }),
        }