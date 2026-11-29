from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect, render

from .forms import UserLoginForm, UserRegisterForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'ثبت‌نام شما با موفقیت انجام شد و وارد سیستم شدید.')
            return redirect('home')
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


class UserLoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = UserLoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(self.request, f'خوش آمدید {form.get_user().username}!')
        return super().form_valid(form)


class UserLogoutView(auth_views.LogoutView):
    def post(self, request, *args, **kwargs):
        messages.info(request, 'با موفقیت از حساب کاربری خود خارج شدید.')
        return super().post(request, *args, **kwargs)
