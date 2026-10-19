from django.db import models
from django.conf import settings

class SeededUser(models.Model): # Represents that a user has been seeded, if not we create one
    key = models.CharField(unique=True)

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seed_record"
    )

    def __str__(self):
        return self.key

    class Meta:
         verbose_name = "Seeded User"

class SeededCourse(models.Model):
    key = models.CharField(unique=True)

    course = models.OneToOneField(
        "courses.Course",
        on_delete=models.CASCADE,
        related_name="seed_record"
    )

    class Meta:
         verbose_name = "Seeded Course"
         
    def __str__(self):
            return self.key