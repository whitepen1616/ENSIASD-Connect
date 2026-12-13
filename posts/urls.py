from django.urls import path

from . import views

urlpatterns = [
    path("", views.feed, name="feed"),
    path("posts/new/", views.post_create, name="post_create"),
    path("posts/mine/", views.my_posts, name="my_posts"),
    path("calendar/", views.calendar_view, name="calendar"),
    path("review/", views.review_queue, name="review_queue"),
    path("review/<int:pk>/approve/", views.post_approve, name="post_approve"),
    path("review/<int:pk>/decline/", views.post_decline, name="post_decline"),
]
