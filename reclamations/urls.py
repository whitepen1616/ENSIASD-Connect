from django.urls import path

from . import views

urlpatterns = [
    path("reclamations/new/", views.reclamation_create, name="reclamation_create"),
    # The navbar links the inbox at /reclamations/
    path("reclamations/", views.reclamation_inbox, name="reclamation_inbox"),
    path("reclamations/<int:pk>/read/", views.reclamation_mark_read, name="reclamation_mark_read"),
]
