from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, logout
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.core.mail import send_mail
from django.conf import settings
from .models import Course, Lesson, Enrollment, Student, LessonCompletion
from .forms import CustomUserCreationForm, UserUpdateForm, StudentUpdateForm
from .filters import CourseFilter





def home(request):
    featured_courses = []
    categories_to_show = ['programming', 'mathematics', 'science']
    for category in categories_to_show:
        course = Course.objects.filter(category=category).order_by('-id').first()
        if course:
            featured_courses.append(course)

    return render(request, "home.html", {
        "courses": featured_courses,
    })


def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            send_mail(
                subject="Welcome to Student LMS 🎉",
                message=f"Hello {user.username},\n\nThank you for registering at Student LMS!",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

            messages.success(request, "Account created successfully! A welcome email was sent.")
            return redirect("dashboard")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()

    return render(request, "register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not user.is_active:
                messages.error(request, "Your account is not activated. Please check your email.")
                return redirect("login")
            login(request, user)
            messages.success(request, f"Welcome {user.username}!")
            if user.is_staff or user.is_superuser:
                return redirect("/admin/")
            return redirect("home")
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, "login.html", {"form": form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect("login")


def course_list(request):
    course_filter = CourseFilter(request.GET, queryset=Course.objects.all())
    categories = Course._meta.get_field('category').choices

    return render(request, 'course_list.html', {
        'courses': course_filter.qs,
        'filter': course_filter,
        'categories': categories,
    })
  


def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = course.lessons.all()
    return render(request, "course_detail.html", {"course": course, "lessons": lessons})


@login_required
def enroll_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    student, created = Student.objects.get_or_create(user=request.user)
    enrollment, created = Enrollment.objects.get_or_create(student=student, course=course)
    if created:
        messages.success(request, f"You have enrolled in {course.title}")
    else:
        messages.info(request, f"You are already enrolled in {course.title}")
    return redirect("my_courses")


@login_required
def my_courses(request):
    try:
        student = request.user.student
        enrollments = student.enrollments.all()
    except Student.DoesNotExist:
        enrollments = []
        messages.info(request, "You don't have a student profile yet.")
    return render(request, "my_courses.html", {"enrollments": enrollments})


@login_required
def watch_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    return render(request, "watch_course.html", {"lesson": lesson})


@login_required
def watch_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = course.lessons.all()
    student = request.user   # ✅ fix

    for lesson in lessons:
        lesson.completion = LessonCompletion.objects.filter(
            student=student, lesson=lesson, completed=True
        ).first()

    return render(request, "watch_course.html", {"course": course, "lessons": lessons})



def is_student(user):
    return hasattr(user, "student") and user.student is not None

@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    student = request.user.student
    enrollments = Enrollment.objects.filter(student=student)

    total_courses = enrollments.count()

    completed_lessons = 0
    total_lessons = 0

    enrollments_with_progress = []

    for enrollment in enrollments:
        course = enrollment.course
        course_lessons = course.lessons.count()
        total_lessons += course_lessons

        completed_in_course = LessonCompletion.objects.filter(
            student=request.user, lesson__course=course, completed=True
        ).count()
        completed_lessons += completed_in_course

        progress = round((completed_in_course / course_lessons) * 100) if course_lessons > 0 else 0

        enrollments_with_progress.append({
            "course": course,
            "progress": progress,
        })

    pending_lessons = total_lessons - completed_lessons
    overall_progress = round((completed_lessons / total_lessons * 100)) if total_lessons > 0 else 0

    stats = [
        {'value': total_courses, 'label': 'Enrolled Courses'},
        {'value': completed_lessons, 'label': 'Lessons Completed'},
        {'value': pending_lessons, 'label': 'Pending Lessons'},
    ]

    context = {
        'enrollments': enrollments_with_progress,
        'stats': stats,
        'overall_progress': overall_progress,
    }
    return render(request, "dashboard.html", context)


@login_required
def toggle_completion(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    student = request.user   
    completion, created = LessonCompletion.objects.get_or_create(student=student, lesson=lesson)
    completion.completed = not completion.completed
    completion.save()
    return redirect('watch_course', course_id=lesson.course.id)


@login_required
def course_lessons(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = Lesson.objects.filter(course=course)

    completed_count = LessonCompletion.objects.filter(student=request.user, lesson__in=lessons, completed=True).count()
    total_lessons = lessons.count()
    progress_percent = int((completed_count / total_lessons) * 100) if total_lessons > 0 else 0

    for lesson in lessons:
        lesson.completion = LessonCompletion.objects.filter(student=request.user, lesson=lesson).first()

    return render(request, 'lessons.html', {
        'course': course,
        'lessons': lessons,
        'completed_count': completed_count,
        'total_lessons': total_lessons,
        'progress_percent': progress_percent,
    })


@login_required
def mark_lesson_completed(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    completion, _ = LessonCompletion.objects.get_or_create(student=request.user, lesson=lesson)
    completion.completed = True
    completion.save()
    return JsonResponse({"status": "success"})


@login_required
def profile(request):
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        student_form = StudentUpdateForm(
            request.POST, request.FILES, instance=request.user.student
        )
        if user_form.is_valid() and student_form.is_valid():
            user_form.save()
            student_form.save()
            return redirect('profile')  
    else:
        user_form = UserUpdateForm(instance=request.user)
        student_form = StudentUpdateForm(instance=request.user.student)

    return render(request, 'profile.html', {
        'user_form': user_form,
        'student_form': student_form,
    })



