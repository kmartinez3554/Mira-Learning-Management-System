from django import forms

from assessments.models import Assignment
from .models import QuestionTemplate

class QuestionBankAssignmentForm(forms.ModelForm):

    # The teacher must select at least one template.
    question_templates = forms.ModelMultipleChoiceField(
        queryset=QuestionTemplate.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=True,
        error_messages={
            "required": "Select at least one question template."
        },
    )

    class Meta:
        model = Assignment

        fields = [
            "title",
            "description",
            "due_at",
            "points_possible",
            "question_templates",
        ]

        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "due_at": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={
                    "class": "form-control",
                    "type": "datetime-local",
                }
            ),
            "points_possible": forms.NumberInput(
                attrs={"class": "form-control", "min": 1}
            ),
        }

    def clean_points_possible(self):
        points = self.cleaned_data["points_possible"]

        if points < 1:
            raise forms.ValidationError(
                "Points must be at least 1."
            )

        return points