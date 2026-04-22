from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views import View
from django.views.generic import ListView

from accounts.mixins import AdminRequiredMixin
from cart.cart import Cart
from coupons.forms import ApplyCouponForm
from coupons.models import Coupon
from products.models import Product

from .forms import CheckoutForm
from .models import Order, OrderItem


def _get_applied_coupon(request: HttpRequest):
    coupon_id = request.session.get("coupon_id")
    if not coupon_id:
        return None
    coupon = Coupon.objects.filter(id=coupon_id).first()
    if coupon is None or not coupon.is_valid():
        request.session.pop("coupon_id", None)
        request.session.modified = True
        return None
    return coupon


class CheckoutView(LoginRequiredMixin, View):
    def get(self, request: HttpRequest) -> HttpResponse:
        cart = Cart(request.session)
        if len(cart) == 0:
            messages.info(request, "Your cart is empty.")
            return redirect("products:home")

        coupon = _get_applied_coupon(request)
        subtotal = cart.get_subtotal()
        discount = Decimal("0.00")
        if coupon:
            discount = (subtotal * Decimal(coupon.discount_percentage) / Decimal("100")).quantize(
                Decimal("0.01")
            )
        total = (subtotal - discount).quantize(Decimal("0.01"))

        return render(
            request,
            "orders/checkout.html",
            {
                "cart_items": list(cart),
                "subtotal": subtotal,
                "coupon": coupon,
                "discount": discount,
                "total": total,
                "apply_coupon_form": ApplyCouponForm(),
                "form": CheckoutForm(
                    initial={
                        "full_name": request.user.get_full_name(),
                        "email": request.user.email,
                    }
                ),
            },
        )

    @transaction.atomic
    def post(self, request: HttpRequest) -> HttpResponse:
        cart = Cart(request.session)
        if len(cart) == 0:
            messages.info(request, "Your cart is empty.")
            return redirect("products:home")

        form = CheckoutForm(request.POST)
        if not form.is_valid():
            cart_items = list(cart)
            coupon = _get_applied_coupon(request)
            subtotal = cart.get_subtotal()
            discount = Decimal("0.00")
            if coupon:
                discount = (
                    subtotal * Decimal(coupon.discount_percentage) / Decimal("100")
                ).quantize(Decimal("0.01"))
            total = (subtotal - discount).quantize(Decimal("0.01"))
            messages.error(request, "Please correct the errors below.")
            return render(
                request,
                "orders/checkout.html",
                {
                    "cart_items": cart_items,
                    "subtotal": subtotal,
                    "coupon": coupon,
                    "discount": discount,
                    "total": total,
                    "apply_coupon_form": ApplyCouponForm(),
                    "form": form,
                },
            )

        coupon = _get_applied_coupon(request)
        subtotal = cart.get_subtotal()
        discount = Decimal("0.00")
        if coupon:
            discount = (subtotal * Decimal(coupon.discount_percentage) / Decimal("100")).quantize(
                Decimal("0.01")
            )
        total = (subtotal - discount).quantize(Decimal("0.01"))

        order = Order.objects.create(user=request.user, total_price=total, status=Order.Status.PENDING)
        for item in cart:
            product: Product = item["product"]
            qty = int(item["quantity"])
            if product.stock_qty < qty:
                messages.error(request, f"Not enough stock for {product.title}.")
                transaction.set_rollback(True)
                return redirect("cart:detail")
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                price=item["price"],
            )
            product.stock_qty -= qty
            product.save(update_fields=["stock_qty"])

        cart.clear()
        request.session.pop("coupon_id", None)
        request.session.modified = True

        messages.success(request, f"Order #{order.id} created.")
        return redirect("orders:history")


class OrderHistoryView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "orders/history.html"
    context_object_name = "orders"
    paginate_by = 20

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related("items__product")
            .order_by("-created_at")
        )


class AdminOrderListView(AdminRequiredMixin, ListView):
    model = Order
    template_name = "dashboard/orders_list.html"
    context_object_name = "orders"
    paginate_by = 50

    def get_queryset(self):
        return Order.objects.select_related("user").prefetch_related("items__product").order_by("-created_at")
