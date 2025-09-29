from django.urls import path
from . import views

urlpatterns = [
    # Home & Auth
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    

    # Courses
    path("courses/", views.course_list, name="course_list"),
    path("courses/<int:course_id>/", views.course_detail, name="course_detail"),
    path("courses/<int:course_id>/enroll/", views.enroll_course, name="enroll_course"),
    path("courses/<int:course_id>/watch/", views.watch_course, name="watch_course"),  

    # My Courses & Lessons
    path("my-courses/", views.my_courses, name="my_courses"),
    path("lessons/<int:lesson_id>/", views.watch_lesson, name="watch_lesson"), 
    path("lessons/<int:lesson_id>/toggle/", views.toggle_completion, name="toggle_completion"),
    path("course/<int:course_id>/lessons/", views.course_lessons, name="course_lessons"),

    # Dashboard & Profile
    path("dashboard/", views.student_dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
]
