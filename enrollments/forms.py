from django import forms

from .models import Enrollment


class EnrollmentGradeForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ('grade', 'evaluation')
        labels = {
            'grade': 'نمره (۰ تا ۲۰)',
            'evaluation': 'ارزیابی و نظر مدرس',
        }
        widgets = {
            'grade': forms.NumberInput(
                attrs={'class': 'form-control', 'min': 0, 'max': 20, 'step': '0.25', 'dir': 'ltr'}
            ),
            'evaluation': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'توضیحات ارزیابی عملکرد دانشجو...'}
            ),
        }

    def clean_grade(self):
        grade = self.cleaned_data.get('grade')
        if grade is not None and (grade < 0 or grade > 20):
            raise forms.ValidationError('نمره باید عددی بین ۰ تا ۲۰ باشد.')
        return grade
