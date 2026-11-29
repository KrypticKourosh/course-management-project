from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django_filters.views import FilterView

from accounts.mixins import InstructorRequiredMixin
from enrollments.models import Enrollment

from .filters import CourseFilter
from .forms import CourseForm, SessionForm
from .models import Course


class CourseListView(FilterView):
    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'
    filterset_class = CourseFilter

    def get_queryset(self):
        return super().get_queryset().select_related('category', 'instructor').order_by('-created_at')


class CourseDetailView(DetailView):
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'

    def get_queryset(self):
        return super().get_queryset().select_related('category', 'instructor')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sessions'] = self.object.session_set.all()
        enrolled_count = Enrollment.objects.filter(course=self.object).count()
        context['enrolled_count'] = enrolled_count
        context['remaining_capacity'] = max(self.object.capacity - enrolled_count, 0)
        if self.request.user.is_authenticated:
            context['is_enrolled'] = Enrollment.objects.filter(
                student=self.request.user,
                course=self.object,
            ).exists()
        else:
            context['is_enrolled'] = False
        return context


class TeachingCoursesView(InstructorRequiredMixin, ListView):
    template_name = 'courses/teaching_courses.html'
    context_object_name = 'courses'

    def get_queryset(self):
        return (
            Course.objects.filter(instructor=self.request.user)
            .select_related('category')
            .order_by('-created_at')
        )


class CourseCreateView(InstructorRequiredMixin, CreateView):
    form_class = CourseForm
    template_name = 'courses/course_form.html'
    success_url = reverse_lazy('courses:teaching')

    def form_valid(self, form):
        form.instance.instructor = self.request.user
        messages.success(self.request, 'دوره جدید با موفقیت ایجاد شد.')
        return super().form_valid(form)


class CourseUpdateView(InstructorRequiredMixin, UpdateView):
    form_class = CourseForm
    template_name = 'courses/course_form.html'
    success_url = reverse_lazy('courses:teaching')

    def get_queryset(self):
        return Course.objects.filter(instructor=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, 'اطلاعات دوره با موفقیت به‌روزرسانی شد.')
        return super().form_valid(form)


class SessionCreateView(InstructorRequiredMixin, CreateView):
    form_class = SessionForm
    template_name = 'courses/session_form.html'

    def get_course(self):
        return get_object_or_404(Course, pk=self.kwargs['course_pk'], instructor=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = self.get_course()
        return context

    def form_valid(self, form):
        form.instance.course = self.get_course()
        messages.success(self.request, 'جلسه جدید با موفقیت به دوره اضافه شد.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('courses:detail', kwargs={'pk': self.kwargs['course_pk']})
