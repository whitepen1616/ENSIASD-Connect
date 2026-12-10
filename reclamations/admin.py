from django.contrib import admin

from .models import Reclamation


@admin.register(Reclamation)
class ReclamationAdmin(admin.ModelAdmin):
    list_display = ("subject", "student", "club", "is_read", "created_at")
    list_filter = ("is_read", "club")
