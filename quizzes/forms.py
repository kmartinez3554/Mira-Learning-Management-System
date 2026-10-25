from django import forms
from .models import Quiz


class QuizForm(forms.ModelForm):
    status = forms.ChoiceField(
        choices=[
            (Quiz.Status.DRAFT, "Draft (only you can see it)"),
            (Quiz.Status.PUBLISHED, "Published (students can see it)"),
        ],
        initial=Quiz.Status.DRAFT,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Quiz
        fields = ["title", "description", "due_at", "weight", "attempts_allowed", "status"]
        labels = {
            "due_at": "Due date (optional)",
            "weight": "Points / Weight",
            "attempts_allowed": "Attempts allowed",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "due_at": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"class": "form-control", "type": "datetime-local"},
            ),
            "weight": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "attempts_allowed": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
        }

    def clean_weight(self):
        weight = self.cleaned_data["weight"]
        if weight < 1:
            raise forms.ValidationError("Points/weight must be at least 1.")
        return weight
