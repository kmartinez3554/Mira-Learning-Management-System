from django.urls import path
from . import views

urlpatterns = [
    path('', views.course_list, name = 'course_list'),
    path('create/', views.course_create, name = 'course_create'),
    path(
        '<int:course_id>/',
        views.course_detail,
        name='course_detail',
    ),
    path(
        '<int:course_id>/classlist/',
        views.classlist,
        name="classlist"
    ),
    path(
        '<int:course_id>/assignments/',
        views.assignment_list,
        name='assignment_list',
    ),
    path(
        '<int:course_id>/assignments/<int:assignment_id>/download/',
        views.assignment_download,
        name='assignment_download',
    ),
]