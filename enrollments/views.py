import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import ListView, UpdateView

from accounts.mixins import InstructorRequiredMixin, StudentRequiredMixin
from accounts.models import User
from courses.models import Course

from .forms import EnrollmentGradeForm
from .models import Enrollment

logger = logging.getLogger(__name__)


@login_required
@require_POST
def enroll_view(request, course_pk):
    if request.user.role != User.Role.STUDENT:
        logger.warning(
            'Non-student enrollment attempt: user=%s course_id=%s',
            request.user.username,
            course_pk,
        )
        messages.error(request, 'فقط دانشجویان می‌توانند در دوره‌ها ثبت‌نام کنند.')
        return redirect('courses:detail', pk=course_pk)

    with transaction.atomic():
        course = get_object_or_404(Course.objects.select_for_update(), pk=course_pk)

        if Enrollment.objects.filter(student=request.user, course=course).exists():
            logger.info(
                'Duplicate enrollment attempt: student=%s course_id=%s',
                request.user.username,
                course.pk,
            )
            messages.info(request, 'شما قبلاً در این دوره ثبت‌نام کرده‌اید.')
            return redirect('courses:detail', pk=course.pk)

        enrolled_count = Enrollment.objects.filter(course=course).count()
        if enrolled_count >= course.capacity:
            logger.warning(
                'Enrollment rejected (capacity full): student=%s course_id=%s',
                request.user.username,
                course.pk,
            )
            messages.error(request, 'متأسفانه ظرفیت این دوره تکمیل شده است.')
            return redirect('courses:detail', pk=course.pk)

        Enrollment.objects.create(student=request.user, course=course)

    logger.info('Student enrolled: student=%s course_id=%s', request.user.username, course.pk)
    messages.success(request, f'ثبت‌نام شما در دوره «{course.title}» با موفقیت انجام شد.')
    return redirect('enrollments:my_courses')


class MyEnrollmentsView(StudentRequiredMixin, ListView):
    template_name = 'enrollments/my_courses.html'
    context_object_name = 'enrollments'

    def get_queryset(self):
        return (
            Enrollment.objects.for_student(self.request.user)
            .select_related('course', 'course__category', 'course__instructor')
            .order_by('-enrolled_at')
        )


class CourseStudentsView(InstructorRequiredMixin, ListView):
    template_name = 'enrollments/course_students.html'
    context_object_name = 'enrollments'

    def get_queryset(self):
        self.course = get_object_or_404(
            Course,
            pk=self.kwargs['course_pk'],
            instructor=self.request.user,
        )
        return (
            Enrollment.objects.filter(course=self.course)
            .select_related('student')
            .order_by('enrolled_at')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['course'] = self.course
        return context


class EnrollmentGradeView(InstructorRequiredMixin, UpdateView):
    form_class = EnrollmentGradeForm
    template_name = 'enrollments/grade_form.html'
    context_object_name = 'enrollment'

    def get_queryset(self):
        return Enrollment.objects.for_instructor(self.request.user).select_related(
            'student', 'course'
        )

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info(
            'Grade updated: enrollment_id=%s student=%s course_id=%s grade=%s instructor=%s',
            self.object.pk,
            self.object.student.username,
            self.object.course_id,
            self.object.grade,
            self.request.user.username,
        )
        messages.success(self.request, 'نمره و ارزیابی دانشجو با موفقیت ثبت شد.')
        return response

    def get_success_url(self):
        return reverse('enrollments:course_students', kwargs={'course_pk': self.object.course_id})
