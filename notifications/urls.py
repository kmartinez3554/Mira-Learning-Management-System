from django.urls import path

from . import views

urlpatterns = [
    path("notifications/<int:course_id>/", views.notification_list, name="notification_list"),
    path("notifications/<int:course_id>/send/", views.notification_send, name="notification_send"),
    path(
        "notifications/<int:course_id>/<int:notification_id>/delete/",
        views.notification_delete,
        name="notification_delete",
    ),
]