from django.urls import path

from . import views

app_name = "products"

urlpatterns = [
    path("", views.ProductListView.as_view(), name="home"),
    path("products/<int:pk>/", views.ProductDetailView.as_view(), name="detail"),

    # Admin dashboard product management
    path("dashboard/products/", views.AdminProductListView.as_view(), name="admin_list"),
    path("dashboard/products/add/", views.AdminProductCreateView.as_view(), name="admin_add"),
    path("dashboard/products/<int:pk>/edit/", views.AdminProductUpdateView.as_view(), name="admin_edit"),
    path("dashboard/products/<int:pk>/delete/", views.AdminProductDeleteView.as_view(), name="admin_delete"),
]
