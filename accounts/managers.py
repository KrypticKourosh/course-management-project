from django.contrib.auth.models import UserManager


class CustomUserManager(UserManager):
    """Custom manager for User with role-based helper queries."""

    def students(self):
        return self.filter(role=self.model.Role.STUDENT)

    def instructors(self):
        return self.filter(role=self.model.Role.INSTRUCTOR)
