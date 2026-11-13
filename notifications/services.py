from django.conf import settings
from django.core.mail import send_mail

from .models import Notification


def notify(recipients, course, title, message="", link=""):
    users = {user.pk: user for user in recipients if user is not None}
    if not users:
        return []

    created = Notification.objects.bulk_create([
        Notification(recipient=user, course=course, title=title, message=message, link=link)
        for user in users.values()
    ])

    body = message
    if link:
        site = getattr(settings, "SITE_URL", "http://localhost:8000")
        body = f"{message}\n\nView it in Mira: {site}{link}".strip()

    for user in users.values():
        if user.email:
            send_mail(f"Mira: {title}", body, None, [user.email], fail_silently=True)

    return created