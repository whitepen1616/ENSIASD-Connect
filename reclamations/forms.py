from django import forms

from accounts.models import Club
from .models import Reclamation


class ReclamationForm(forms.ModelForm):
    club = forms.ModelChoiceField(
        queryset=Club.objects.all().order_by("-is_bde", "name"),
        label="Send to",
        empty_label="Choose a club or the BDE",
    )

    class Meta:
        model = Reclamation
        fields = ["club", "subject", "message"]

    def clean_subject(self):
        subject = self.cleaned_data["subject"].strip()
        if len(subject) < 5:
            raise forms.ValidationError("The subject must have at least 5 characters.")
        return subject

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("The message must have at least 10 characters.")
        return message
