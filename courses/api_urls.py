from django.urls import path
from . import api_views

app_name = 'api'

urlpatterns = [
    path('auth/token/', api_views.api_token_auth, name='token_auth'),
    path('courses/', api_views.CourseListAPIView.as_view(), name='course_list'),
    path('courses/<slug:slug>/', api_views.CourseDetailAPIView.as_view(), name='course_detail'),
    path('courses/<slug:slug>/enroll/', api_views.api_enroll, name='enroll'),
    path('categories/', api_views.CategoryListAPIView.as_view(), name='category_list'),
    path('my-courses/', api_views.EnrollmentListAPIView.as_view(), name='my_courses'),
]
