from django.urls import path
from . import views

urlpatterns = [
    path("", views.product_list, name="product_list"),
    path("tambah/", views.product_add, name="product_add"),
    path("<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("<int:pk>/hapus/", views.product_delete, name="product_delete"),
    path("kategori/", views.category_list, name="category_list"),
    path("kategori/<int:pk>/hapus/", views.category_delete, name="category_delete"),
    path("stok/", views.stock_adjust, name="stock_adjust"),
    path("stok/riwayat/", views.stock_history, name="stock_history"),
]
