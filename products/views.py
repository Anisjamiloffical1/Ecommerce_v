from django.contrib import messages
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from django.urls import reverse_lazy

from accounts.mixins import AdminRequiredMixin

from .forms import ProductForm
from .models import Product


class ProductListView(ListView):
    model = Product
    template_name = "products/home.html"
    context_object_name = "products"
    paginate_by = 9

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(title__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "").strip()
        return ctx


class ProductDetailView(DetailView):
    model = Product
    template_name = "products/detail.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        from reviews.models import Review

        ctx["reviews"] = Review.objects.filter(product=self.object).select_related("user")
        return ctx


class AdminProductListView(AdminRequiredMixin, ListView):
    model = Product
    template_name = "dashboard/products_list.html"
    context_object_name = "products"
    paginate_by = 20


class AdminProductCreateView(AdminRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "dashboard/product_form.html"
    success_url = reverse_lazy("products:admin_list")

    def form_valid(self, form):
        messages.success(self.request, "Product created.")
        return super().form_valid(form)


class AdminProductUpdateView(AdminRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "dashboard/product_form.html"
    success_url = reverse_lazy("products:admin_list")

    def form_valid(self, form):
        messages.success(self.request, "Product updated.")
        return super().form_valid(form)


class AdminProductDeleteView(AdminRequiredMixin, DeleteView):
    model = Product
    template_name = "dashboard/product_confirm_delete.html"
    success_url = reverse_lazy("products:admin_list")

    def delete(self, request, *args, **kwargs):
        messages.info(self.request, "Product deleted.")
        return super().delete(request, *args, **kwargs)
