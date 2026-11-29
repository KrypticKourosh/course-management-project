from django.urls import path

from . import views

app_name = 'enrollments'

urlpatterns = [
    path('my-courses/', views.MyEnrollmentsView.as_view(), name='my_courses'),
    path('enroll/<int:course_pk>/', views.enroll_view, name='enroll'),
    path('course/<int:course_pk>/students/', views.CourseStudentsView.as_view(), name='course_students'),
    path('<int:pk>/grade/', views.EnrollmentGradeView.as_view(), name='grade'),
]
