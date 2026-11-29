import datetime

import jdatetime
from django import forms

from .models import Course, Session

PERSIAN_TO_ENGLISH_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹', '0123456789')


class JalaliDateField(forms.CharField):
    """Form field that accepts a Jalali date string (YYYY/MM/DD) and returns a Gregorian date."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault(
            'widget',
            forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'مثلاً 1405/09/15',
                    'dir': 'ltr',
                }
            ),
        )
        kwargs.setdefault('help_text', 'تاریخ را به صورت شمسی وارد کنید (سال/ماه/روز).')
        super().__init__(*args, **kwargs)

    def prepare_value(self, value):
        if isinstance(value, datetime.date):
            return jdatetime.date.fromgregorian(date=value).strftime('%Y/%m/%d')
        return super().prepare_value(value)

    def to_python(self, value):
        if not value:
            return None
        normalized = str(value).strip().translate(PERSIAN_TO_ENGLISH_DIGITS).replace('-', '/')
        parts = normalized.split('/')
        if len(parts) != 3:
            raise forms.ValidationError('فرمت تاریخ نامعتبر است. مثال صحیح: 1405/09/15')
        try:
            year, month, day = (int(part) for part in parts)
            return jdatetime.date(year, month, day).togregorian()
        except ValueError:
            raise forms.ValidationError('تاریخ شمسی وارد شده معتبر نیست.')


class CourseForm(forms.ModelForm):
    start_date = JalaliDateField(label='تاریخ شروع')
    end_date = JalaliDateField(label='تاریخ پایان')

    class Meta:
        model = Course
        fields = ('title', 'category', 'description', 'capacity', 'start_date', 'end_date', 'price')
        labels = {
            'title': 'عنوان دوره',
            'category': 'دسته‌بندی (موضوع)',
            'description': 'توضیحات دوره',
            'capacity': 'ظرفیت (نفر)',
            'price': 'قیمت (تومان)',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً آموزش جامع جنگو'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'توضیحات کامل درباره سرفصل‌ها...'}
            ),
            'capacity': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        if start_date and end_date and end_date < start_date:
            raise forms.ValidationError('تاریخ پایان دوره نمی‌تواند قبل از تاریخ شروع باشد.')
        return cleaned_data


class SessionForm(forms.ModelForm):
    date = JalaliDateField(label='تاریخ برگزاری')

    class Meta:
        model = Session
        fields = ('title', 'date', 'start_time', 'end_time')
        labels = {
            'title': 'عنوان جلسه',
            'start_time': 'ساعت شروع',
            'end_time': 'ساعت پایان',
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً جلسه اول: معرفی MTV'}),
            'start_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        if start_time and end_time and end_time <= start_time:
            raise forms.ValidationError('ساعت پایان جلسه باید بعد از ساعت شروع باشد.')
        return cleaned_data
