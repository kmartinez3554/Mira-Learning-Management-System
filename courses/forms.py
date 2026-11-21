from django import forms

from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'section', 'description', 'start_date', 'end_date', 'semester', 'banner', 'color']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course name'
            }),
            'section': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 101'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course description',
                'rows': 3
            }),
            'start_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            ),
            'end_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'class': 'form-control',
                    'type': 'date'
                }
            ),
            'semester': forms.Select(attrs={
                'class': 'form-select'
            }),
            'banner': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*'
            }),
            'color': forms.Select(attrs={
              'class': 'form-select'
            }),
        }


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].required = True
        self.fields['section'].required = True
        self.fields['semester'].required = False
        self.fields['semester'].initial = Course.Semester.FALL

        # Keep course color optional for existing course creation.
        self.fields['color'].required = False
        self.fields['color'].initial = Course.Color.BLUE


    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get('name')
        section = cleaned_data.get('section')
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')

        if start_date and end_date and end_date < start_date:
            self.add_error(
                'end_date',
                'End date cannot be before the start date.'
            )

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