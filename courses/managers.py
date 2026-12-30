from django.db import models
from django.db.models import Count, F
from django.utils import timezone


class CourseQuerySet(models.QuerySet):
    """Chainable QuerySet methods for Course filtering and statistics."""

    def with_enrolled_count(self):
        return self.annotate(enrolled_count=Count('enrollment'))

    def available(self):
        return self.with_enrolled_count().filter(enrolled_count__lt=F('capacity'))

    def upcoming(self):
        return self.filter(end_date__gte=timezone.localdate())

    def free(self):
        return self.filter(price=0)

    def for_instructor(self, user):
        return self.filter(instructor=user)


class SessionQuerySet(models.QuerySet):
    """Chainable QuerySet methods for Session queries."""

    def upcoming(self):
        return self.filter(date__gte=timezone.localdate())

    def for_course(self, course):
        return self.filter(course=course)
