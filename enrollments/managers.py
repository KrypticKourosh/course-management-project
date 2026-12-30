from django.db import models


class EnrollmentQuerySet(models.QuerySet):
    """Chainable QuerySet methods for Enrollment filtering by status and owner."""

    def graded(self):
        return self.filter(grade__isnull=False)

    def ungraded(self):
        return self.filter(grade__isnull=True)

    def for_student(self, user):
        return self.filter(student=user)

    def for_instructor(self, user):
        return self.filter(course__instructor=user)
