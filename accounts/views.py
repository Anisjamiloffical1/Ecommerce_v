from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.views import LoginView
from django.core.mail import send_mail
from django.db.models import Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views import View
from django.views.generic import TemplateView

from .forms import LoginForm, BootstrapRegisterForm
from .mixins import AdminRequiredMixin
from .tokens import parse_email_verification_token, make_email_verification_token

User = get_user_model()


class RegisterView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, "accounts/register.html", {"form": BootstrapRegisterForm()})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = BootstrapRegisterForm(request.POST)
        if not form.is_valid():
            return render(request, "accounts/register.html", {"form": form})

        user = form.save(commit=False)
        user.email = form.cleaned_data["email"]
        user.is_active = True
        user.save()

        token = make_email_verification_token(user_id=user.id, email=user.email)
        verify_url = request.build_absolute_uri(
            reverse("accounts:verify_email") + "?" + urlencode({"token": token})
        )
        send_mail(
            subject=f"Verify your email for {settings.SITE_NAME}",
            message=f"Click to verify your email: {verify_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        if hasattr(user, "mark_verification_sent"):
            user.mark_verification_sent()
        messages.success(request, "Account created. Please verify your email (check console email).")
        return redirect("accounts:login")


class VerifyEmailView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        token = request.GET.get("token", "")
        if not token:
            messages.error(request, "Invalid verification link.")
            return redirect("accounts:login")

        try:
            parsed = parse_email_verification_token(token)
        except Exception:
            messages.error(request, "Verification link is invalid or expired.")
            return redirect("accounts:login")

        user = User.objects.filter(id=parsed.user_id, email__iexact=parsed.email).first()
        if user is None:
            messages.error(request, "User not found for verification link.")
            return redirect("accounts:login")

        if not getattr(user, "email_verified", False):
            user.email_verified = True
            user.save(update_fields=["email_verified"])
        messages.success(request, "Email verified. You can now log in.")
        return redirect("accounts:login")


class AppLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm


class LogoutView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        logout(request)
        messages.info(request, "You have been logged out.")
        return redirect("products:home")


class DashboardView(AdminRequiredMixin, TemplateView):
    template_name = "dashboard/index.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from products.models import Product
        from orders.models import Order

        ctx["total_products"] = Product.objects.count()
        ctx["total_orders"] = Order.objects.count()
        ctx["total_users"] = User.objects.count()
        return ctx

from django.shortcuts import render

# Create your views here.
