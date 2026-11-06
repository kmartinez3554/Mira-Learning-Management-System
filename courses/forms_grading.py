from decimal import Decimal

from django import forms


class GraderScoreForm(forms.Form):
    proposed_score = forms.DecimalField(
        label="Proposed Score",
        min_value=Decimal("0"),
        max_digits=7,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "step": "0.01",
            "min": "0",
        }),
    )

    def __init__(self, *args, points_possible, **kwargs):
        super().__init__(*args, **kwargs)
        self.points_possible = points_possible

    def clean_proposed_score(self):
        score = self.cleaned_data["proposed_score"]

        if score > self.points_possible:
            raise forms.ValidationError(
                f"Score cannot exceed "
                f"{self.points_possible} points."
            )

        return score
