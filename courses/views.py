from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView
from django.views.decorators.http import require_POST

from .models import Course, Enrollment, Lesson, LessonProgress


class CourseListView(ListView):
    queryset = Course.objects.prefetch_related('lessons').all()
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'


class CourseDetailView(DetailView):
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'

    def get_queryset(self):
        return Course.objects.prefetch_related('lessons').all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        course = self.object
        completed_ids = []
        is_enrolled = False

        if user.is_authenticated:
            is_enrolled = Enrollment.objects.filter(user=user, course=course).exists()
            if is_enrolled:
                completed_ids = list(
                    LessonProgress.objects.filter(user=user, lesson__course=course)
                    .values_list('lesson_id', flat=True)
                )

        context['lessons'] = course.lessons.all()
        context['is_enrolled'] = is_enrolled
        context['completed_lessons'] = completed_ids
        return context


class MyCoursesView(LoginRequiredMixin, ListView):
    template_name = 'courses/my_courses.html'
    context_object_name = 'courses'

    def get_queryset(self):
        return (
            Course.objects.filter(enrollments__user=self.request.user)
            .distinct()
            .prefetch_related('lessons')
        )


class LessonDetailView(LoginRequiredMixin, DetailView):
    model = Lesson
    template_name = 'courses/lesson_detail.html'
    context_object_name = 'lesson'

    def get_queryset(self):
        return Lesson.objects.select_related('course').all()

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        course = get_object_or_404(Course, pk=kwargs['course_pk'])
        self.course = course
        if not Enrollment.objects.filter(user=request.user, course=course).exists():
            messages.error(request, 'Enroll in the course to view lessons.')
            return redirect('courses:course_detail', pk=course.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_object(self, queryset=None):
        lesson = super().get_object(queryset)
        if lesson.course_id != self.course.pk:
            raise Lesson.DoesNotExist
        return lesson

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        LessonProgress.objects.update_or_create(
            user=request.user,
            lesson=self.object,
        )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = self.course
        return context


class SignUpView(CreateView):
    form_class = UserCreationForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('login')


@login_required
@require_POST
def enroll_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    Enrollment.objects.get_or_create(user=request.user, course=course)
    messages.success(request, 'Enrollment saved.')
    return redirect('courses:course_detail', pk=course.pk)
