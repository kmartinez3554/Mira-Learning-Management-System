from django import template

from ..models import Notification

register = template.Library()


@register.simple_tag
def recent_notifications(user, course, limit=5):
    return list(
        Notification.objects.filter(recipient=user, course=course).order_by("-created_at", "-id")[:limit]
    )


@register.simple_tag
def unread_notification_count(user, course):
    return Notification.objects.filter(recipient=user, course=course, is_read=False).count()