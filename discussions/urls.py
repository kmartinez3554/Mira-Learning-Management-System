
from django.urls import path
from . import views


urlpatterns = [
    path(
        "<int:course_id>/",
        views.discussion_list,
        name="discussion_list",
    ),
    path(
        "<int:course_id>/new/",
        views.discussion_create,
        name="discussion_create",
    ),
    path(
        "<int:course_id>/<int:discussion_id>/",
        views.discussion_detail,
        name="discussion_detail",
    ),
    path(
        "<int:course_id>/<int:discussion_id>/edit/",
        views.discussion_edit,
        name="discussion_edit",
    ),
    path(
        "<int:course_id>/<int:discussion_id>/publish/",
        views.discussion_publish,
        name="discussion_publish",
    ),
    path(
        "<int:course_id>/<int:discussion_id>/unpublish/",
        views.discussion_unpublish,
        name="discussion_unpublish",
    ),
    path(
        "<int:course_id>/<int:discussion_id>/reply/",
        views.discussion_reply,
        name="discussion_reply",
    ),
    path(
        "<int:course_id>/<int:discussion_id>/attachment/",
        views.discussion_attachment,
        name="discussion_attachment",
    ),
]
