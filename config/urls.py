"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from django.conf import settings
from courses.views import calendar_view, calendar_day_view

urlpatterns = [
    path('admin/', admin.site.urls),

    path('courses/', include('question_bank.urls')),
    path('courses/', include('quizzes.urls')),
    path('discussions/', include('discussions.urls')),
    path('', include('public.urls')),
    path('', include('accounts.urls')),
    path('', include('notifications.urls')),
    path('courses/', include('courses.urls')),
    path('mail', RedirectView.as_view(url=settings.MAILPIT_URL), name='mail'),
    path('calendar/', calendar_view, name='calendar'),
    path('textbooks/', include('student_resources.urls')),
    path("calendar/day/<int:year>/<int:month>/<int:day>/", calendar_day_view, name="calendar_day"),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)