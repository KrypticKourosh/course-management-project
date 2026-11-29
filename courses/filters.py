import django_filters
from django import forms
from django.db.models import Q

from .models import Category, Course


class CourseFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method='filter_search',
        label='جستجو',
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'جستجو بر اساس عنوان یا توضیحات دوره...',
            }
        ),
    )
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.all(),
        empty_label='همه دسته‌بندی‌ها',
        label='دسته‌بندی',
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Course
        fields = ['q', 'category']

    def filter_search(self, queryset, name, value):
        value = value.strip()
        if not value:
            return queryset
        return queryset.filter(
            Q(title__icontains=value) | Q(description__icontains=value)
        )
