from django.db import models

from accounts.models import Club, Student


class Reclamation(models.Model):
    """A message from a student to a club (or to the BDE, which is a club)."""

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="reclamations")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="reclamations")
    subject = models.CharField(max_length=150)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["club", "is_read"])]

    def __str__(self):
        return f"{self.subject} -> {self.club}"
