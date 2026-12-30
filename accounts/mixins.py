import logging

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect

from .models import User

logger = logging.getLogger(__name__)


class RoleRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Restrict access to authenticated users with a specific role."""

    required_role = None
    permission_denied_message = 'شما اجازه دسترسی به این بخش را ندارید.'

    def test_func(self):
        return self.request.user.role == self.required_role

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            logger.warning(
                'Unauthorized access attempt: user=%s role=%s path=%s',
                self.request.user.username,
                self.request.user.role,
                self.request.path,
            )
            messages.error(self.request, self.permission_denied_message)
            return redirect('courses:list')
        return super().handle_no_permission()


class InstructorRequiredMixin(RoleRequiredMixin):
    required_role = User.Role.INSTRUCTOR
    permission_denied_message = 'فقط مدرسان مجاز به دسترسی به این بخش هستند.'


class StudentRequiredMixin(RoleRequiredMixin):
    required_role = User.Role.STUDENT
    permission_denied_message = 'فقط دانشجویان مجاز به دسترسی به این بخش هستند.'
