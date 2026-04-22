from django.urls import path

from . import views

app_name = "coupons"

urlpatterns = [
    path("dashboard/", views.AdminCouponListView.as_view(), name="admin_list"),
    path("dashboard/add/", views.AdminCouponCreateView.as_view(), name="admin_add"),
    path("dashboard/<int:pk>/edit/", views.AdminCouponUpdateView.as_view(), name="admin_edit"),
    path("dashboard/<int:pk>/delete/", views.AdminCouponDeleteView.as_view(), name="admin_delete"),
    path("apply/", views.ApplyCouponView.as_view(), name="apply"),
    path("remove/", views.RemoveCouponView.as_view(), name="remove"),
]
