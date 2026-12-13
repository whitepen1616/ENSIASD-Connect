"""
Post and Event models for ENSIASD Connect.

Posts are created by a club (or the BDE admin's club account) in `pending` state
and become visible on the feed, club pages, and calendar once approved by an admin.
"""
from django.conf import settings
from django.db import models

from accounts.models import Club


class Post(models.Model):
    """A publication created by a club (or the BDE) and moderated by an admin."""

    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        APPROVED = "approved", "Approuvée"
        DECLINED = "declined", "Refusée"

    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="posts")
    content = models.TextField()
    image = models.ImageField(upload_to="posts/", blank=True, null=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_posts",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["club", "-created_at"]),
        ]

    def __str__(self):
        preview = self.content[:40].replace("\n", " ")
        return f"{self.club} — {preview} ({self.status})"


class Event(models.Model):
    """Optional event linked to a Post; shown on the calendar only when approved."""

    post = models.OneToOneField(Post, on_delete=models.CASCADE, related_name="event")
    title = models.CharField(max_length=150)
    event_date = models.DateTimeField()
    location = models.CharField(max_length=150, blank=True)

    class Meta:
        ordering = ["event_date"]
        indexes = [models.Index(fields=["event_date"])]

    def __str__(self):
        return f"{self.title} ({self.event_date:%d/%m/%Y %H:%M})"
