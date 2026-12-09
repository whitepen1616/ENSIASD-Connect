from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from .models import Club

User = get_user_model()
MAX_PICTURE_MB = 2


def validate_picture_size(image):
    if image and image.size > MAX_PICTURE_MB * 1024 * 1024:
        raise ValidationError(f"L'image est trop lourde (maximum {MAX_PICTURE_MB} Mo).")


class EmailAuthenticationForm(AuthenticationForm):
    """Login form: academic email + password."""

    username = forms.EmailField(
        label="Adresse e-mail",
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email"}),
    )
    password = forms.CharField(
        label="Mot de passe",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )
    error_messages = {
        "invalid_login": "Adresse e-mail ou mot de passe incorrect.",
        "inactive": "Ce compte est désactivé. Contactez le BDE.",
    }


class ProfilePictureForm(forms.ModelForm):
    """Change the profile picture. The email is never editable here."""

    class Meta:
        model = User
        fields = ["profile_picture"]
        labels = {"profile_picture": "Nouvelle photo de profil"}
        widgets = {"profile_picture": forms.FileInput(attrs={"accept": "image/*"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field = self.fields["profile_picture"]
        field.required = True
        field.validators.append(validate_picture_size)
        field.error_messages["required"] = "Choisissez une image."


class ClubProfileForm(forms.ModelForm):
    """A club edits its description and its logo (the logo lives on the user)."""

    profile_picture = forms.ImageField(
        label="Logo du club",
        required=False,
        validators=[validate_picture_size],
        widget=forms.FileInput(attrs={"accept": "image/*"}),
    )

    class Meta:
        model = Club
        fields = ["description"]
        labels = {"description": "Description"}
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}

    def save(self, commit=True):
        club = super().save(commit=commit)
        picture = self.cleaned_data.get("profile_picture")
        if picture:
            club.user.profile_picture = picture
            club.user.save(update_fields=["profile_picture"])
        return club
