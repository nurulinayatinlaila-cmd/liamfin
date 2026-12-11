from django.conf import settings
from django.db import models


class Category(models.Model):
    name = models.CharField("Nama kategori", max_length=100, unique=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products", verbose_name="Kategori")
    name = models.CharField("Nama produk", max_length=150)
    description = models.TextField("Deskripsi", blank=True)
    price = models.DecimalField("Harga", max_digits=12, decimal_places=0)
    stock = models.PositiveIntegerField("Stok", default=0)
    is_active = models.BooleanField("Aktif dijual", default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def low_stock(self):
        return self.stock <= 5


class StockHistory(models.Model):
    TYPES = [("in", "Stok masuk"), ("out", "Stok keluar"), ("sale", "Penjualan"), ("initial", "Stok awal")]
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="histories")
    change_type = models.CharField(max_length=10, choices=TYPES)
    quantity = models.IntegerField(help_text="Perubahan stok, negatif jika berkurang")
    stock_after = models.PositiveIntegerField()
    note = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
