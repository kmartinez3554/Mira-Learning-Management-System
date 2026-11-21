from django.conf import settings
from django.db import models


class Course(models.Model):
    class Color(models.TextChoices):
        BLUE = "primary", "Blue"
        GREEN = "success", "Green"
        RED = "danger", "Red"
        YELLOW = "warning", "Yellow"
        TEAL = "info", "Teal"
        GRAY = "secondary", "Gray"

    name = models.CharField(max_length=120)
    course_code = models.CharField(blank=True, default='')
    section = models.CharField(max_length=50, blank=True)
    description = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    banner = models.ImageField(
        upload_to='course_banners/',
        blank=True,
        null=True,
    )

    color = models.CharField(
        max_length=20,
        choices=Color.choices,
        default=Color.BLUE,
        help_text="Color used to identify this course in Mira.",
    )

    class Semester(models.TextChoices):
        FALL = 'fall', 'Fall'
        WINTER = 'winter', 'Winter'
        SPRING = 'spring', 'Spring'
        SUMMER = 'summer', 'Summer'

    semester = models.CharField(
        max_length=10,
        choices=Semester.choices,
        default=Semester.FALL,
    )
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='courses_taught',
        limit_choices_to={'role': 'teacher'},
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
 
    class Meta:
        ordering = ('name', 'section')

    def __str__(self):
        if self.section:
            return f'{self.name} - {self.section}'
        return self.name


class Enrollment(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='enrollments',
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='enrollments',
        limit_choices_to={'role': 'student'},
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('course', 'student')
        constraints = [
            models.UniqueConstraint(
                fields=('course', 'student'),
                name='courses_unique_student_enrollment',
            ),
        ]

    def __str__(self):
        return f'{self.student} in {self.course}'

class CourseGrader(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete = models.CASCADE,
        related_name = 'graders'
    )

    grader = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete = models.CASCADE,
        related_name = 'grading_courses',
        limit_choices_to = {'role': 'grader'}
    )

    assigned_at = models.DateTimeField(
        auto_now_add = True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields = ['course', 'grader'],
                name = 'unique_course_grader'
            )
        ]

    def __str__(self):
        return f'{self.grader} - {self.course}'