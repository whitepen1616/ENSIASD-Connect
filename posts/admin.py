from django.contrib import admin

from .models import Event, Post


class EventInline(admin.StackedInline):
    model = Event
    extra = 0
    max_num = 1


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("club", "status", "created_at", "reviewed_by", "reviewed_at")
    list_filter = ("status", "club")
    search_fields = ("content", "club__name")
    inlines = [EventInline]


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "event_date", "location", "post")
    list_filter = ("post__status", "post__club")
    search_fields = ("title", "location")
