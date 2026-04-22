from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from accounts.mixins import AdminRequiredMixin

from .forms import CouponForm
from .models import Coupon


class AdminCouponListView(AdminRequiredMixin, ListView):
    model = Coupon
    template_name = "dashboard/coupons_list.html"
    context_object_name = "coupons"
    paginate_by = 50


class AdminCouponCreateView(AdminRequiredMixin, CreateView):
    model = Coupon
    form_class = CouponForm
    template_name = "dashboard/coupon_form.html"
    success_url = reverse_lazy("coupons:admin_list")

    def form_valid(self, form):
        messages.success(self.request, "Coupon created.")
        return super().form_valid(form)


class AdminCouponUpdateView(AdminRequiredMixin, UpdateView):
    model = Coupon
    form_class = CouponForm
    template_name = "dashboard/coupon_form.html"
    success_url = reverse_lazy("coupons:admin_list")

    def form_valid(self, form):
        messages.success(self.request, "Coupon updated.")
        return super().form_valid(form)


class AdminCouponDeleteView(AdminRequiredMixin, DeleteView):
    model = Coupon
    template_name = "dashboard/coupon_confirm_delete.html"
    success_url = reverse_lazy("coupons:admin_list")

    def delete(self, request, *args, **kwargs):
        messages.info(self.request, "Coupon deleted.")
        return super().delete(request, *args, **kwargs)


class ApplyCouponView(View):
    def post(self, request):
        code = (request.POST.get("code") or "").strip()
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if coupon is None or not coupon.is_valid():
            request.session.pop("coupon_id", None)
            messages.error(request, "Invalid or expired coupon.")
        else:
            request.session["coupon_id"] = coupon.id
            messages.success(request, f"Coupon applied ({coupon.discount_percentage}% off).")
        request.session.modified = True
        return redirect("orders:checkout")


class RemoveCouponView(View):
    def post(self, request):
        request.session.pop("coupon_id", None)
        request.session.modified = True
        messages.info(request, "Coupon removed.")
        return redirect("orders:checkout")
from django.shortcuts import render

# Create your views here.
