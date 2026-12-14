from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeView,
    PasswordChangeDoneView,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView,
)
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView

from .forms import EmailLoginForm, ProfileForm, RegisterForm

User = get_user_model()


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "users/register.html"
    success_url = reverse_lazy("users:register_done")


class RegisterDoneView(TemplateView):
    template_name = "users/register_done.html"


class ProfileView(LoginRequiredMixin, DetailView):
    model = User
    template_name = "users/profile.html"
    context_object_name = "profile_user"

    def get_object(self, queryset=None):
        return self.request.user


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "users/profile_form.html"
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        return self.request.user


# Стандартные представления аутентификации — только шаблоны/URL
class CRMFirstLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = EmailLoginForm
    redirect_authenticated_user = True


class CRMLogoutView(LogoutView):
    next_page = reverse_lazy("homepage:index")


class CRMPasswordChangeView(PasswordChangeView):
    template_name = "users/password_change_form.html"
    success_url = reverse_lazy("users:password_change_done")


class CRMPasswordChangeDoneView(PasswordChangeDoneView):
    template_name = "users/password_change_done.html"


class CRMPasswordResetView(PasswordResetView):
    template_name = "users/password_reset_form.html"
    email_template_name = "users/password_reset_email.html"
    subject_template_name = "users/password_reset_subject.txt"
    success_url = reverse_lazy("users:password_reset_done")


class CRMPasswordResetDoneView(PasswordResetDoneView):
    template_name = "users/password_reset_done.html"


class CRMPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("users:password_reset_complete")


class CRMPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "users/password_reset_complete.html"
