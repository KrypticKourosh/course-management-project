import logging

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django_filters.views import FilterView

from accounts.mixins import InstructorRequiredMixin
from enrollments.models import Enrollment

from .filters import CourseFilter
from .forms import CourseForm, SessionForm
from .models import Category, Course

logger = logging.getLogger(__name__)


class CourseListView(FilterView):
    model = Course
    template_name = 'courses/course_list.html'
    context_object_name = 'courses'
    filterset_class = CourseFilter

    def get_queryset(self):
        return super().get_queryset().select_related('category', 'instructor').order_by('-created_at')

    def get(self, request, *args, **kwargs):
        if request.GET.get('clear_cookie') == '1':
            response = redirect('courses:list')
            response.delete_cookie('last_category')
            return response

        response = super().get(request, *args, **kwargs)
        category_id = request.GET.get('category', '').strip()
        if category_id.isdigit():
            response.set_cookie(
                'last_category',
                category_id,
                max_age=7 * 24 * 60 * 60,
                httponly=True,
                samesite='Lax',
            )
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        recent_ids = self.request.session.get('recently_viewed', [])
        if recent_ids:
            courses_by_id = Course.objects.select_related('category').in_bulk(recent_ids)
            context['recent_courses'] = [
                courses_by_id[cid] for cid in recent_ids if cid in courses_by_id
            ]
        else:
            context['recent_courses'] = []

        last_category_id = self.request.COOKIES.get('last_category')
        if last_category_id and last_category_id.isdigit() and not self.request.GET.get('category'):
            context['cookie_category'] = Category.objects.filter(pk=int(last_category_id)).first()

        return context


class CourseDetailView(DetailView):
    model = Course
    template_name = 'courses/course_detail.html'
    context_object_name = 'course'

    def get_queryset(self):
        return super().get_queryset().select_related('category', 'instructor')

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        recent_ids = request.session.get('recently_viewed', [])
        course_id = self.object.pk
        if course_id in recent_ids:
            recent_ids.remove(course_id)
        recent_ids.insert(0, course_id)
        request.session['recently_viewed'] = recent_ids[:4]
        return response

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
            Course.objects.for_instructor(self.request.user)
            .with_enrolled_count()
            .select_related('category')
            .order_by('-created_at')
        )


class CourseCreateView(InstructorRequiredMixin, CreateView):
    form_class = CourseForm
    template_name = 'courses/course_form.html'
    success_url = reverse_lazy('courses:teaching')

    def form_valid(self, form):
        form.instance.instructor = self.request.user
        response = super().form_valid(form)
        logger.info(
            'Course created: id=%s title=%s instructor=%s',
            self.object.pk,
            self.object.title,
            self.request.user.username,
        )
        messages.success(self.request, 'دوره جدید با موفقیت ایجاد شد.')
        return response


class CourseUpdateView(InstructorRequiredMixin, UpdateView):
    form_class = CourseForm
    template_name = 'courses/course_form.html'
    success_url = reverse_lazy('courses:teaching')

    def get_queryset(self):
        return Course.objects.for_instructor(self.request.user)

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info(
            'Course updated: id=%s title=%s instructor=%s',
            self.object.pk,
            self.object.title,
            self.request.user.username,
        )
        messages.success(self.request, 'اطلاعات دوره با موفقیت به‌روزرسانی شد.')
        return response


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
        response = super().form_valid(form)
        logger.info(
            'Session created: id=%s course_id=%s instructor=%s',
            self.object.pk,
            self.object.course_id,
            self.request.user.username,
        )
        messages.success(self.request, 'جلسه جدید با موفقیت به دوره اضافه شد.')
        return response

    def get_success_url(self):
        return reverse('courses:detail', kwargs={'pk': self.kwargs['course_pk']})
