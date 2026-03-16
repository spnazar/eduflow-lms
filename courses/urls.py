from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list, name='list'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('create/', views.course_create, name='create'),
    path('<slug:slug>/', views.course_detail, name='detail'),
    path('<slug:slug>/edit/', views.course_edit, name='edit'),
    path('<slug:slug>/manage/', views.course_manage, name='manage'),
    path('<slug:slug>/analytics/', views.course_analytics, name='analytics'),
    path('<slug:slug>/enroll/', views.enroll_course, name='enroll'),
    path('<slug:slug>/learn/', views.course_learn, name='learn'),
    path('<slug:course_slug>/lesson/<int:lesson_pk>/', views.lesson_view, name='lesson'),
    path('<slug:course_slug>/lesson/<int:lesson_pk>/complete/', views.complete_lesson, name='complete_lesson'),
    path('<slug:course_slug>/quiz/<int:quiz_pk>/submit/', views.submit_quiz, name='submit_quiz'),
    path('<slug:course_slug>/module/create/', views.module_create, name='module_create'),
    path('<slug:course_slug>/module/<int:module_pk>/lesson/create/', views.lesson_create, name='lesson_create'),
]
