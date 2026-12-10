from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

# These decorators are written by Aymane in accounts/decorators.py
from accounts.decorators import club_required, student_required

from .forms import ReclamationForm
from .models import Reclamation


@student_required
def reclamation_create(request):
    """A student sends a reclamation to a club or to the BDE."""
    if request.method == "POST":
        form = ReclamationForm(request.POST)
        if form.is_valid():
            reclamation = form.save(commit=False)
            reclamation.student = request.user.student  # never taken from the form
            reclamation.save()
            messages.success(request, "Your reclamation has been sent.")
            return redirect("reclamation_create")
    else:
        form = ReclamationForm()
    return render(request, "reclamations/reclamation_form.html", {"form": form})


@club_required
def reclamation_inbox(request):
    """A club (or the BDE) sees ONLY the reclamations sent to it."""
    club = request.user.club
    reclamations = club.reclamations.select_related("student__user")
    context = {
        "club": club,
        "reclamations": reclamations,
        "unread_count": reclamations.filter(is_read=False).count(),
    }
    return render(request, "reclamations/reclamation_inbox.html", context)


@club_required
@require_POST
def reclamation_mark_read(request, pk):
    # club=request.user.club means a club cannot touch another club's messages (404).
    reclamation = get_object_or_404(Reclamation, pk=pk, club=request.user.club)
    reclamation.is_read = True
    reclamation.save(update_fields=["is_read"])
    return redirect("reclamation_inbox")
