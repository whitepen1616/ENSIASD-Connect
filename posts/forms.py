from django import forms

from .models import Event, Post

MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ["content", "image"]
        labels = {
            "content": "Contenu",
            "image": "Image (optionnel)",
        }
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Partagez une actualité, une annonce ou un événement...",
                }
            ),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
        }

    def clean_content(self):
        content = self.cleaned_data["content"].strip()
        if len(content) < 5:
            raise forms.ValidationError("Le contenu doit contenir au moins 5 caractères.")
        return content

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if image and image.size > MAX_IMAGE_SIZE_BYTES:
            raise forms.ValidationError("L'image ne doit pas dépasser 5 Mo.")
        return image


class EventForm(forms.ModelForm):
    title = forms.CharField(
        max_length=150,
        required=False,
        label="Titre de l'événement",
        widget=forms.TextInput(attrs={"placeholder": "Ex. : Atelier Robotique"}),
    )
    event_date = forms.DateTimeField(
        required=False,
        label="Date et heure",
        input_formats=["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"],
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )
    location = forms.CharField(
        max_length=150,
        required=False,
        label="Lieu (optionnel)",
        widget=forms.TextInput(attrs={"placeholder": "Ex. : Amphi 2"}),
    )

    class Meta:
        model = Event
        fields = ["title", "event_date", "location"]

    def clean(self):
        cleaned_data = super().clean()
        title = (cleaned_data.get("title") or "").strip()
        event_date = cleaned_data.get("event_date")
        location = (cleaned_data.get("location") or "").strip()

        cleaned_data["title"] = title
        cleaned_data["location"] = location

        has_any_field = bool(title or event_date or location)
        if has_any_field:
            if not title:
                self.add_error("title", "Veuillez indiquer le titre de l'événement.")
            if not event_date:
                self.add_error("event_date", "Veuillez indiquer la date et l'heure de l'événement.")

        return cleaned_data

    def has_event_data(self):
        return bool(self.cleaned_data.get("title") and self.cleaned_data.get("event_date"))
