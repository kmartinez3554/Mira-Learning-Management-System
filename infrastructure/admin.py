from django.contrib import admin
from .models import SeededCourse, SeededUser


@admin.register(SeededUser)
class SeededUserAdmin(admin.ModelAdmin):
    list_display = ("key", "user")
    search_fields = (
        "key",
        "user__email",
        "user__first_name",
        "user__last_name",
    )
    list_filter = ("user__role",)
    list_select_related = ("user",)


@admin.register(SeededCourse)
class SeededCourseAdmin(admin.ModelAdmin):
    list_display = ("key", "course")
    search_fields = (
        "key",
        "course__course_code",
        "course__name",
        "course__section",
    )
    list_select_related = ("course",)
