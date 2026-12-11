from django.conf import settings
from django.db import models


class Income(models.Model):
    """Pemasukan LAIN di luar penjualan. Penjualan dibaca dari tabel Transaction (tidak diduplikasi di sini)."""
    date = models.DateField("Tanggal")
    description = models.CharField("Keterangan", max_length=200)
    amount = models.DecimalField("Nominal", max_digits=12, decimal_places=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]


class Expense(models.Model):
    CATEGORIES = [("bahan", "Bahan baku (bunga, kertas, pita)"), ("operasional", "Operasional (listrik, sewa)"),
                  ("gaji", "Gaji / upah"), ("transport", "Transport / pengiriman"), ("lainnya", "Lainnya")]
    date = models.DateField("Tanggal")
    category = models.CharField("Kategori", max_length=15, choices=CATEGORIES, default="bahan")
    description = models.CharField("Keterangan", max_length=200)
    amount = models.DecimalField("Nominal", max_digits=12, decimal_places=0)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
