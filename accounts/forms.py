from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

User = get_user_model()


def _style_fields(fields):
    """Add consistent styling class to all non-checkbox form widgets."""
    for field in fields.values():
        if isinstance(field.widget, forms.CheckboxInput):
            continue
        existing_class = field.widget.attrs.get('class', '')
        field.widget.attrs['class'] = f'{existing_class} form-control'.strip()


class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='ایمیل',
        help_text='یک ایمیل معتبر وارد کنید (برای تایید حساب در مراحل بعدی استفاده می‌شود).',
        widget=forms.EmailInput(attrs={'placeholder': 'example@email.com', 'dir': 'ltr'}),
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'phone')
        labels = {
            'username': 'نام کاربری',
            'first_name': 'نام',
            'last_name': 'نام خانوادگی',
            'role': 'نقش کاربری',
            'phone': 'شماره تماس',
        }
        help_texts = {
            'username': 'الزامی. حداکثر ۱۵۰ کاراکتر؛ فقط حروف انگلیسی، اعداد و نمادهای @/./+/-/_ مجاز است.',
            'phone': 'اختیاری. مثال: 09123456789',
            'role': 'مشخص کنید به عنوان دانشجو ثبت‌نام می‌کنید یا مدرس.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'placeholder': 'مثلاً ali_rezaei', 'dir': 'ltr'})
        self.fields['first_name'].widget.attrs.update({'placeholder': 'نام خود را وارد کنید'})
        self.fields['last_name'].widget.attrs.update({'placeholder': 'نام خانوادگی خود را وارد کنید'})
        self.fields['phone'].widget.attrs.update({'placeholder': '09123456789', 'dir': 'ltr'})

        self.fields['password1'].label = 'رمز عبور'
        self.fields['password1'].help_text = (
            'حداقل ۸ کاراکتر باشد، کاملاً عددی نباشد و شبیه نام کاربری یا رمزهای رایج نباشد.'
        )
        self.fields['password1'].widget.attrs.update({'placeholder': '••••••••', 'dir': 'ltr'})

        self.fields['password2'].label = 'تکرار رمز عبور'
        self.fields['password2'].help_text = 'برای اطمینان، رمز عبور را دقیقاً دوباره وارد کنید.'
        self.fields['password2'].widget.attrs.update({'placeholder': '••••••••', 'dir': 'ltr'})

        _style_fields(self.fields)


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='نام کاربری',
        widget=forms.TextInput(attrs={'placeholder': 'نام کاربری خود را وارد کنید', 'dir': 'ltr'}),
    )
    password = forms.CharField(
        label='رمز عبور',
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': '••••••••', 'dir': 'ltr'}),
    )
    remember_me = forms.BooleanField(
        required=False,
        initial=True,
        label='مرا به خاطر بسپار',
    )

    error_messages = {
        'invalid_login': 'نام کاربری یا رمز عبور اشتباه است. لطفاً دقت کنید که حروف بزرگ و کوچک صحیح باشد.',
        'inactive': 'این حساب کاربری غیرفعال است.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style_fields(self.fields)
