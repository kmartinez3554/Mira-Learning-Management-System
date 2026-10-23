from django import forms

from .models import Assignment


class AssignmentForm(forms.ModelForm):
    status = forms.ChoiceField(
        choices=[
            (Assignment.Status.DRAFT, "Draft (only you can see it)"),
            (Assignment.Status.PUBLISHED, "Published (students can see it)"),
        ],
        initial=Assignment.Status.DRAFT,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Assignment
        fields = ["title", "description", "due_at", "points_possible", "attachment", "status"]
        labels = {
            "due_at": "Due date (optional)",
            "points_possible": "Points",
            "attachment": "File for students (optional)",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "due_at": forms.DateTimeInput(
                format="%Y-%m-%dT%H:%M",
                attrs={"class": "form-control", "type": "datetime-local"},
            ),
            "points_possible": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "attachment": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_points_possible(self):
        points = self.cleaned_data["points_possible"]
        if points < 1:
            raise forms.ValidationError("Points must be at least 1.")
        return points