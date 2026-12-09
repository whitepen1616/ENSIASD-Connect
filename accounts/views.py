from django.apps import apps
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Case, IntegerField, When
from django.shortcuts import get_object_or_404, redirect, render

from .decorators import club_required
from .forms import ClubProfileForm, EmailAuthenticationForm, ProfilePictureForm
from .models import Club
from .utils import home_for

POSTS_PER_PAGE = 10


class CustomLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = EmailAuthenticationForm
    redirect_authenticated_user = True

    def get_default_redirect_url(self):
        return home_for(self.request.user)


def _approved_posts(club):
    """Approved posts of one club, newest first.

    ASSUMPTION (Ismail's models): posts.Post has `club` (FK to Club),
    `status` ("approved" when published) and `created_at`.
    Returns an empty list until the Post model exists.
    """
    try:
        Post = apps.get_model("posts", "Post")
    except LookupError:
        return []
    return Post.objects.filter(club=club, status="approved").order_by("-created_at")


@login_required
def club_list(request):
    """All clubs, with the BDE (admin account) first."""
    clubs = (
        Club.objects.select_related("user")
        .annotate(
            bde_first=Case(When(user__role="admin", then=0), default=1, output_field=IntegerField())
        )
        .order_by("bde_first", "name")
    )
    return render(request, "accounts/club_list.html", {"clubs": clubs})


@login_required
def club_detail(request, pk):
    """Public club profile with the club's approved posts."""
    club = get_object_or_404(Club.objects.select_related("user"), pk=pk)
    page_obj = Paginator(_approved_posts(club), POSTS_PER_PAGE).get_page(request.GET.get("page"))
    # The template reads `page_obj|default:posts`, so BOTH names must exist in the context.
    return render(
        request,
        "accounts/club_profile.html",
        {"club": club, "page_obj": page_obj, "posts": page_obj},
    )


@club_required
def club_profile_edit(request):
    """A club (or the BDE) edits its own description and logo."""
    club = get_object_or_404(Club, pk=request.user.pk)
    form = ClubProfileForm(request.POST or None, request.FILES or None, instance=club)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profil du club mis à jour.")
        return redirect("club_detail", pk=club.pk)
    return render(request, "accounts/club_profile_form.html", {"form": form, "club": club})


@login_required
def profile(request):
    """Personal settings for every role: change the picture and the password.

    The email is shown but can never be changed.
    """
    picture_form = ProfilePictureForm(instance=request.user)
    password_form = PasswordChangeForm(request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "picture":
            picture_form = ProfilePictureForm(request.POST, request.FILES, instance=request.user)
            if picture_form.is_valid():
                picture_form.save()
                messages.success(request, "Photo de profil mise à jour.")
                return redirect("profile")
        elif action == "password":
            password_form = PasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)  # stay logged in
                messages.success(request, "Mot de passe modifié.")
                return redirect("profile")

    return render(
        request,
        "accounts/profile.html",
        {"picture_form": picture_form, "password_form": password_form},
    )
