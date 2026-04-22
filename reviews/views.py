from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from products.models import Product

from .forms import ReviewForm
from .models import Review


class AddReviewView(LoginRequiredMixin, View):
    def get(self, request, product_id: int):
        product = get_object_or_404(Product, id=product_id)
        return render(request, "reviews/add.html", {"form": ReviewForm(), "product": product})

    def post(self, request, product_id: int):
        product = get_object_or_404(Product, id=product_id)
        form = ReviewForm(request.POST)
        if not form.is_valid():
            return render(request, "reviews/add.html", {"form": form, "product": product})

        rating = int(form.cleaned_data["rating"])
        if rating < 1 or rating > 5:
            form.add_error("rating", "Rating must be between 1 and 5.")
            return render(request, "reviews/add.html", {"form": form, "product": product})

        Review.objects.update_or_create(
            user=request.user,
            product=product,
            defaults={"rating": rating, "comment": form.cleaned_data["comment"]},
        )
        messages.success(request, "Review saved.")
        return redirect(product.get_absolute_url())
