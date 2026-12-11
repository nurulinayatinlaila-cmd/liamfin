from django.urls import path
from . import views

urlpatterns = [
    path("penjualan/baru/", views.sale_new, name="sale_new"),
    path("riwayat/", views.sale_history, name="sale_history"),
    path("riwayat/<int:pk>/", views.sale_receipt, name="sale_receipt"),
    path("pengeluaran/", views.expense_list, name="expense_list"),
    path("pemasukan/", views.income_list, name="income_list"),
]
