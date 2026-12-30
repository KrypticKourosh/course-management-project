import logging

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect, render

from .forms import UserLoginForm, UserRegisterForm

logger = logging.getLogger(__name__)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            logger.info('New user registered: username=%s role=%s', user.username, user.role)
            messages.success(request, 'ثبت‌نام شما با موفقیت انجام شد و وارد سیستم شدید.')
            return redirect('home')
        logger.warning('Invalid registration attempt: fields=%s', list(form.errors.keys()))
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


class UserLoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = UserLoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        remember_me = bool(form.cleaned_data.get('remember_me'))
        if not remember_me:
            self.request.session.set_expiry(0)
        else:
            self.request.session.set_expiry(1209600)
        logger.info('User logged in: username=%s remember_me=%s', form.get_user().username, remember_me)
        messages.success(self.request, f'خوش آمدید {form.get_user().username}!')
        return super().form_valid(form)

    def form_invalid(self, form):
        logger.warning('Failed login attempt: username=%s', self.request.POST.get('username', ''))
        return super().form_invalid(form)


class UserLogoutView(auth_views.LogoutView):
    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            logger.info('User logged out: username=%s', request.user.username)
        messages.info(request, 'با موفقیت از حساب کاربری خود خارج شدید.')
        return super().post(request, *args, **kwargs)
