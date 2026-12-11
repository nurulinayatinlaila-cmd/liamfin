from django.conf import settings
from django.db import models
from django.utils import timezone


class Transaction(models.Model):
    STATUS = [("berhasil", "Berhasil"), ("batal", "Dibatalkan")]
    PAYMENT = [("tunai", "Tunai"), ("transfer", "Transfer Bank"), ("qris", "QRIS")]
    code = models.CharField(max_length=30, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    cashier = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="transactions")
    payment_method = models.CharField(max_length=10, choices=PAYMENT, default="tunai")
    total = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    status = models.CharField(max_length=10, choices=STATUS, default="berhasil")

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.code or f"Transaksi #{self.pk}"


class TransactionDetail(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name="details")
    product = models.ForeignKey("products.Product", on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField("Harga saat transaksi", max_digits=12, decimal_places=0)
    subtotal = models.DecimalField(max_digits=12, decimal_places=0)
