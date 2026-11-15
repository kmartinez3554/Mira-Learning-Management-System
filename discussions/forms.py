
from django import forms

from .models import Discussion, DiscussionReply


class DiscussionForm(forms.ModelForm):
    class Meta:
        model = Discussion
        fields = ["title", "description", "attachment"]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Discussion title"}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 5}
            ),
            "attachment": forms.ClearableFileInput(
                attrs={"class": "form-control"}
            ),
        }


class DiscussionReplyForm(forms.ModelForm):
    class Meta:
        model = DiscussionReply
        fields = ["message"]
        widgets = {
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Write your reply...",
                }
            ),
        }
