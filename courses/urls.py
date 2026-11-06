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
        '<int:course_id>/classlist/manage-roster/',
        views.manage_roster,
        name='manage_roster',
    ),
    path(
        '<int:course_id>/classlist/manage-roster/students/',
        views.roster_student_search,
        name='roster_student_search',
    ),
    path(
        '<int:course_id>/classlist/manage-roster/update/',
        views.roster_update,
        name='roster_update',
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
    path(
        '<int:course_id>/assignments/<int:assignment_id>/submit/',
        views.assignment_submit,
        name='assignment_submit',
    ),

    path(
        '<int:course_id>/assignments/new/',
        views.assignment_create,
        name='assignment_create',
    ),
    path(
        '<int:course_id>/assignments/<int:assignment_id>/publish/',
        views.assignment_publish,
        name='assignment_publish',
    ),

    path(
        '<int:course_id>/assignments/<int:assignment_id>/problems/',
        views.assignment_document,
        name='assignment_document',
    ),
    path(
        '<int:course_id>/assignments/<int:assignment_id>/problems/<int:link_id>/remove/',
        views.assignment_remove_question,
        name='assignment_remove_question',
    ),

    path(
        '<int:course_id>/assignments/<int:assignment_id>/generate-files/',
        views.assignment_generate_files,
        name='assignment_generate_files',
    ),
    path(
        '<int:course_id>/assignments/<int:assignment_id>/answer-key/',
        views.assignment_answer_key,
        name='assignment_answer_key',
    ),
    path(
        '<int:course_id>/grading/',
        views.grader_submissions,
        name='grader_submissions'
    ),
    path(
        "<int:course_id>/grading/<int:submission_id>/",
        views.grader_grade_submission,
        name="grader_grade_submission",
    ),
]