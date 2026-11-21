from datetime import datetime, time

from django import forms
from django.utils import timezone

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
    due_date = forms.DateField(
        required=False,
        label="Due date (optional)",
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    due_time = forms.TimeField(
        required=False,
        label="Due time (default 11:59 PM)",
        widget=forms.TimeInput(
            format="%H:%M",
            attrs={"class": "form-control", "type": "time"},
        ),
    )

    class Meta:
        model = Quiz
        fields = ["title", "description", "weight", "attempts_allowed", "status"]
        labels = {
            "weight": "Points / Weight",
            "attempts_allowed": "Attempts allowed",
        }
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "weight": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
            "attempts_allowed": forms.NumberInput(attrs={"class": "form-control", "min": 1}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.due_at:
            due_at = timezone.localtime(self.instance.due_at)
            self.fields["due_date"].initial = due_at.date()
            self.fields["due_time"].initial = due_at.time().replace(tzinfo=None)

    def clean(self):
        cleaned_data = super().clean()
        due_date = cleaned_data.get("due_date")
        due_time = cleaned_data.get("due_time")
        if due_date:
            cleaned_data["due_at"] = timezone.make_aware(
                datetime.combine(due_date, due_time or time(23, 59))
            )
        else:
            cleaned_data["due_at"] = None
        return cleaned_data

    def save(self, commit=True):
        quiz = super().save(commit=False)
        quiz.due_at = self.cleaned_data.get("due_at")
        if commit:
            quiz.save()
        return quiz

    def clean_weight(self):
        weight = self.cleaned_data["weight"]
        if weight < 1:
            raise forms.ValidationError("Points/weight must be at least 1.")
        return weight
