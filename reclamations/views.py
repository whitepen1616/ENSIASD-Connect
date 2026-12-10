from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required, student_required
from accounts.models import Club

from .forms import ReclamationForm
from .models import Reclamation

# Only real club accounts have an inbox. The admin has no Club row, so
# club_required (club + admin) would crash on request.user.club.
club_only = role_required("club")


@student_required
def reclamation_create(request):
    """A student sends a reclamation to a club or to the BDE."""
    if request.method == "POST":
        form = ReclamationForm(request.POST)
        if form.is_valid():
            reclamation = form.save(commit=False)
            reclamation.student = request.user.student  # never taken from the form
            reclamation.save()
            messages.success(request, "Votre réclamation a été envoyée.")
            return redirect("reclamation_create")
        club = None
    else:
        # Opened from a club profile: /reclamations/new/?club=<pk>
        club = Club.objects.filter(pk=request.GET.get("club") or None).first()
        form = ReclamationForm(initial={"club": club.pk} if club else None)
    return render(request, "reclamations/reclamation_form.html", {"form": form, "club": club})


@club_only
def reclamation_inbox(request):
    """A club (or the BDE) sees ONLY the reclamations sent to it."""
    club = request.user.club
    reclamations = club.reclamations.select_related("student__user")
    context = {
        "club": club,
        "reclamations": reclamations,
        "unread_count": reclamations.filter(is_read=False).count(),
    }
    return render(request, "reclamations/inbox.html", context)


@club_only
@require_POST
def reclamation_mark_read(request, pk):
    # club=request.user.club means a club cannot touch another club's messages (404).
    reclamation = get_object_or_404(Reclamation, pk=pk, club=request.user.club)
    reclamation.is_read = True
    reclamation.save(update_fields=["is_read"])
    return redirect("reclamation_inbox")
