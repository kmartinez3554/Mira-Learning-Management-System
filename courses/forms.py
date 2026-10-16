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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].required = True
        self.fields['section'].required = True

    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get('name')
        section = cleaned_data.get('section')

        if name and section:
            duplicate = Course.objects.filter(
                name__iexact=name,
                section__iexact=section
            ).exclude(pk=self.instance.pk).exists()

            if duplicate:
                raise forms.ValidationError(
                    'A course with this name and section already exists.'
                )

        return cleaned_data