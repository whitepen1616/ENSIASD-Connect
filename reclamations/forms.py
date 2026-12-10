from django import forms

from accounts.models import Club
from .models import Reclamation


class ReclamationForm(forms.ModelForm):
    club = forms.ModelChoiceField(
        queryset=Club.objects.all().order_by("name"),
        label="Destinataire",
        empty_label="Choisissez un club ou le BDE",
    )

    class Meta:
        model = Reclamation
        fields = ["club", "subject", "message"]
        labels = {"subject": "Objet", "message": "Message"}

    def clean_subject(self):
        subject = self.cleaned_data["subject"].strip()
        if len(subject) < 5:
            raise forms.ValidationError("L'objet doit contenir au moins 5 caractères.")
        return subject

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Le message doit contenir au moins 10 caractères.")
        return message
