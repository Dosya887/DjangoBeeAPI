from django.urls import path
from .views import (
    PostsAPIView, SinglePostAPIView, EditPostAPIView,
    DeletePostAPIView, ArchivePostAPIView,
    CommentsAPIView, LikesAPIView
)

urlpatterns = [
    path("posts/", PostsAPIView.as_view()),
    path("posts/<int:post_id>/", SinglePostAPIView.as_view()),
    path("posts/edit/", EditPostAPIView.as_view()),
    path("posts/delete/", DeletePostAPIView.as_view()),
    path("posts/archive/", ArchivePostAPIView.as_view()),

    path("comments/", CommentsAPIView.as_view()),
    path("likes/", LikesAPIView.as_view()),
]
