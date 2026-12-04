from datetime import date, time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from courses.models import Category, Course, Session
from enrollments.models import Enrollment

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate the database with sample Persian test data for instructors, students, courses, sessions, and enrollments.'

    def handle(self, *args, **options):
        instructor1, created = User.objects.get_or_create(
            username='ostad_ahmadi',
            defaults={
                'email': 'ahmadi@example.com',
                'first_name': 'محمد',
                'last_name': 'احمدی',
                'role': User.Role.INSTRUCTOR,
                'phone': '09121112233',
            },
        )
        if created:
            instructor1.set_password('TestPass123!')
            instructor1.save()

        instructor2, created = User.objects.get_or_create(
            username='ostad_karimi',
            defaults={
                'email': 'karimi@example.com',
                'first_name': 'مریم',
                'last_name': 'کریمی',
                'role': User.Role.INSTRUCTOR,
                'phone': '09124445566',
            },
        )
        if created:
            instructor2.set_password('TestPass123!')
            instructor2.save()

        students = []
        student_specs = [
            ('ali_rezaei', 'علی', 'رضایی', 'ali@example.com'),
            ('sara_mohammadi', 'سارا', 'محمدی', 'sara@example.com'),
            ('reza_hosseini', 'رضا', 'حسینی', 'reza@example.com'),
        ]
        for username, first_name, last_name, email in student_specs:
            student, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'role': User.Role.STUDENT,
                },
            )
            if created:
                student.set_password('TestPass123!')
                student.save()
            students.append(student)

        categories = {}
        for cat_name in ['برنامه‌نویسی وب', 'پایگاه داده', 'هوش مصنوعی', 'طراحی رابط کاربری']:
            cat, _ = Category.objects.get_or_create(name=cat_name)
            categories[cat_name] = cat

        course1, _ = Course.objects.get_or_create(
            title='آموزش جامع جنگو (Django)',
            defaults={
                'description': 'یادگیری اصولی و پروژه‌محور فریم‌ورک جنگو از مدل‌سازی تا استقرار.',
                'category': categories['برنامه‌نویسی وب'],
                'instructor': instructor1,
                'capacity': 20,
                'start_date': date(2026, 12, 5),
                'end_date': date(2027, 2, 10),
                'price': Decimal('2500000'),
            },
        )

        course2, _ = Course.objects.get_or_create(
            title='طراحی و بهینه‌سازی PostgreSQL',
            defaults={
                'description': 'آشنایی عمیق با ایندکس‌ها، تراکنش‌ها و کوئری‌نویسی حرفه‌ای در پستگرس.',
                'category': categories['پایگاه داده'],
                'instructor': instructor1,
                'capacity': 2,
                'start_date': date(2026, 12, 10),
                'end_date': date(2027, 1, 25),
                'price': Decimal('1800000'),
            },
        )

        course3, _ = Course.objects.get_or_create(
            title='مبانی یادگیری ماشین با پایتون',
            defaults={
                'description': 'شروع عملی با الگوریتم‌های یادگیری ماشین و کتابخانه scikit-learn.',
                'category': categories['هوش مصنوعی'],
                'instructor': instructor2,
                'capacity': 15,
                'start_date': date(2026, 12, 15),
                'end_date': date(2027, 2, 20),
                'price': Decimal('0'),
            },
        )

        session_specs = [
            (course1, 'جلسه ۱: معماری MTV و ساختار پروژه', date(2026, 12, 5), time(16, 0), time(18, 0)),
            (course1, 'جلسه ۲: کار با مدل‌ها و ORM', date(2026, 12, 8), time(16, 0), time(18, 0)),
            (course2, 'جلسه ۱: نرمال‌سازی و کلیدهای خارجی', date(2026, 12, 10), time(18, 0), time(20, 0)),
            (course3, 'جلسه ۱: مقدمه‌ای بر داده‌کاوی', date(2026, 12, 15), time(14, 0), time(16, 0)),
        ]
        for course, title, session_date, start_t, end_t in session_specs:
            Session.objects.get_or_create(
                course=course,
                title=title,
                defaults={
                    'date': session_date,
                    'start_time': start_t,
                    'end_time': end_t,
                },
            )

        Enrollment.objects.get_or_create(
            student=students[0],
            course=course1,
            defaults={
                'grade': Decimal('19.50'),
                'evaluation': 'عملکرد بسیار عالی و تحویل به‌موقع تمرین‌ها.',
            },
        )
        Enrollment.objects.get_or_create(
            student=students[1],
            course=course1,
  
        )
        Enrollment.objects.get_or_create(
            student=students[0],
            course=course2,
        )

        self.stdout.write(self.style.SUCCESS('داده‌های تستی با موفقیت در دیتابیس ثبت شدند!'))
        self.stdout.write('رمز عبور تمام کاربران تستی: TestPass123!')
