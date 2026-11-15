from django.contrib import admin

from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "recipient", "course", "is_read", "created_at")
    list_filter = ("is_read", "course")
    search_fields = ("title", "recipient__email")