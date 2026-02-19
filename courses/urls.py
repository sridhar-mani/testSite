from django.urls import path

from .views import (
    CourseDetailView,
    CourseListView,
    LessonDetailView,
    MyCoursesView,
    SignUpView,
    enroll_course,
)

app_name = 'courses'

urlpatterns = [
    path('', CourseListView.as_view(), name='course_list'),
    path('my-courses/', MyCoursesView.as_view(), name='my_courses'),
    path('courses/<int:pk>/', CourseDetailView.as_view(), name='course_detail'),
    path('courses/<int:pk>/enroll/', enroll_course, name='course_enroll'),
    path('courses/<int:course_pk>/lessons/<int:pk>/', LessonDetailView.as_view(), name='lesson_detail'),
    path('accounts/signup/', SignUpView.as_view(), name='signup'),
]
