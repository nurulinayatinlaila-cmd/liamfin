from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/kasir/", views.kasir_dashboard, name="kasir_dashboard"),
    path("dashboard/admin/", views.admin_dashboard, name="admin_dashboard"),
    path("dashboard/owner/", views.owner_dashboard, name="owner_dashboard"),
]
