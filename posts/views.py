from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.decorators import admin_required, club_required
from accounts.models import Club

from .forms import EventForm, PostForm
from .models import Event, Post

POSTS_PER_PAGE = 10


def _get_user_club(user):
    """Return the Club row linked to `user`, or None (e.g. an admin without a Club row)."""
    return Club.objects.filter(user=user).first()


@login_required
def feed(request):
    """Main feed showing only approved posts, newest first."""
    posts = (
        Post.objects.filter(status=Post.Status.APPROVED)
        .select_related("club", "event")
    )
    page_obj = Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get("page"))
    return render(request, "posts/feed.html", {"page_obj": page_obj})


@club_required
def post_create(request):
    """A club (or the BDE with a Club profile) submits a new post and optional event."""
    club = _get_user_club(request.user)
    if club is None:
        return HttpResponseForbidden("Votre compte n'est associé à aucun profil de club.")

    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        event_form = EventForm(request.POST)
        if form.is_valid() and event_form.is_valid():
            with transaction.atomic():
                post = form.save(commit=False)
                post.club = club  # never taken from the form
                post.status = Post.Status.PENDING
                post.save()

                if event_form.has_event_data():
                    event = event_form.save(commit=False)
                    event.post = post
                    event.save()

            messages.success(request, "Votre publication a été envoyée pour validation.")
            return redirect("my_posts")
    else:
        form = PostForm()
        event_form = EventForm()

    return render(
        request,
        "posts/post_form.html",
        {"form": form, "event_form": event_form},
    )


@club_required
def my_posts(request):
    """A club sees all of its own posts (pending, approved, and declined)."""
    club = _get_user_club(request.user)
    if club is None:
        return HttpResponseForbidden("Votre compte n'est associé à aucun profil de club.")

    posts = Post.objects.filter(club=club).select_related("club", "event")
    page_obj = Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get("page"))
    return render(
        request,
        "posts/my_posts.html",
        {"page_obj": page_obj, "club": club},
    )


@login_required
def calendar_view(request):
    """Campus calendar displaying only events whose parent post is approved."""
    now = timezone.now()
    events = (
        Event.objects.filter(post__status=Post.Status.APPROVED)
        .select_related("post", "post__club")
        .order_by("event_date")
    )
    upcoming_events = events.filter(event_date__gte=now)
    past_events = events.filter(event_date__lt=now).order_by("-event_date")
    return render(
        request,
        "posts/calendar.html",
        {
            "events": events,
            "upcoming_events": upcoming_events,
            "past_events": past_events,
        },
    )


@admin_required
def review_queue(request):
    """Pending posts waiting for BDE admin approval (oldest first)."""
    posts = (
        Post.objects.filter(status=Post.Status.PENDING)
        .select_related("club", "event")
        .order_by("created_at")
    )
    return render(request, "posts/review_queue.html", {"posts": posts})


@admin_required
@require_POST
def post_approve(request, pk):
    """Approve a pending post so it appears on the feed and calendar."""
    post = get_object_or_404(Post, pk=pk)
    if post.status != Post.Status.PENDING:
        messages.info(request, "Cette publication a déjà été traitée.")
        return redirect("review_queue")

    post.status = Post.Status.APPROVED
    post.reviewed_by = request.user
    post.reviewed_at = timezone.now()
    post.save(update_fields=["status", "reviewed_by", "reviewed_at"])
    messages.success(request, f"Publication de {post.club.name} approuvée.")
    return redirect("review_queue")


@admin_required
@require_POST
def post_decline(request, pk):
    """Decline a pending post so it stays hidden from the feed and calendar."""
    post = get_object_or_404(Post, pk=pk)
    if post.status != Post.Status.PENDING:
        messages.info(request, "Cette publication a déjà été traitée.")
        return redirect("review_queue")

    post.status = Post.Status.DECLINED
    post.reviewed_by = request.user
    post.reviewed_at = timezone.now()
    post.save(update_fields=["status", "reviewed_by", "reviewed_at"])
    messages.warning(request, f"Publication de {post.club.name} refusée.")
    return redirect("review_queue")
