from django.urls import path
from django.views.generic.base import RedirectView
from . import views

urlpatterns = [
    path('', views.course_list, name = 'course_list'),
    path('create/', views.course_create, name = 'course_create'),
    path(
        '<int:course_id>/',
        RedirectView.as_view(pattern_name='course_detail', permanent=False),
        name='course_detail_legacy',
    ),
    path(
        '<int:course_id>/classlist/',
        views.classlist,
        name="classlist"
    )
]
