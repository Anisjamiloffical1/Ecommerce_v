from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from products.models import Product

from .cart import Cart


class CartDetailView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        cart = Cart(request.session)
        return render(
            request,
            "cart/detail.html",
            {
                "cart_items": list(cart),
                "subtotal": cart.get_subtotal(),
            },
        )


class CartAddView(View):
    def post(self, request: HttpRequest, product_id: int) -> HttpResponse:
        product = get_object_or_404(Product, id=product_id)
        qty = int(request.POST.get("quantity", "1") or "1")
        qty = max(1, qty)
        if product.stock_qty <= 0:
            messages.error(request, "This product is out of stock.")
            return redirect(product.get_absolute_url())

        cart = Cart(request.session)
        cart.add(product, quantity=qty)
        messages.success(request, "Added to cart.")
        return redirect("cart:detail")


class CartUpdateView(View):
    def post(self, request: HttpRequest, product_id: int) -> HttpResponse:
        product = get_object_or_404(Product, id=product_id)
        qty = int(request.POST.get("quantity", "1") or "1")
        qty = max(1, qty)
        cart = Cart(request.session)
        cart.add(product, quantity=qty, override_quantity=True)
        messages.success(request, "Cart updated.")
        return redirect("cart:detail")


class CartRemoveView(View):
    def post(self, request: HttpRequest, product_id: int) -> HttpResponse:
        product = get_object_or_404(Product, id=product_id)
        cart = Cart(request.session)
        cart.remove(product)
        messages.info(request, "Item removed.")
        return redirect("cart:detail")
