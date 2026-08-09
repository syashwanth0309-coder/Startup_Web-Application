from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView, PasswordResetConfirmView
from django.urls import reverse_lazy
from django.views.generic import CreateView

from apps.core.models import SiteSettings
from .forms import SignUpForm


class SiteSettingsContextFixMixin:
    """
    Django's auth views (LoginView, PasswordReset*View) inject their own
    `site`/`site_name` context (from django.contrib.sites) after context
    processors run, which silently shadows our `site` = SiteSettings object
    used everywhere in base.html/navbar/footer. This restores it.
    """

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["site"] = SiteSettings.objects.current()
        return context


class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("core:home")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Welcome! Your account has been created.")
        return response


class AppLoginView(SiteSettingsContextFixMixin, LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class AppLogoutView(LogoutView):
    next_page = "core:home"


class AppPasswordResetView(SiteSettingsContextFixMixin, PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/password_reset_email.html"
    success_url = reverse_lazy("accounts:password_reset_done")


class AppPasswordResetConfirmView(SiteSettingsContextFixMixin, PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:login")
