from django.urls import path
from . import views

urlpatterns = [
    path("laporan/penjualan/", views.sales_report, name="sales_report"),
    path("laporan/arus-kas/", views.cashflow, name="cashflow"),
    path("laporan/laba-rugi/", views.profit_loss, name="profit_loss"),
]
