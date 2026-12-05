from django import forms

from .models import SavedEvent


class SavedEventForm(forms.ModelForm):

    class Meta:
        model = SavedEvent
        fields = ["status", "note"]
        widgets = {
            "status": forms.Select(attrs={"class": "form-select"}),
            "note": forms.Textarea(attrs={"class": "form-control", "rows": 4,
                                          "placeholder": "e.g., Going with friends, budget $80 a ticket"}),
        }
