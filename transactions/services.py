from django.db import transaction
from django.utils import timezone

from products.models import Product, StockHistory
from .models import Transaction, TransactionDetail


@transaction.atomic
def create_sale(user, items, payment_method):
    """
    items: {product_id: jumlah}
    Semua langkah (transaksi, detail, stok, riwayat stok) berada dalam
    satu atomic transaction. Jika ada error, semuanya dibatalkan.
    """
    if not items:
        raise ValueError("Pilih minimal satu produk.")
    products = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=items.keys(), is_active=True)}
    trx = Transaction.objects.create(cashier=user, payment_method=payment_method)
    trx.code = f"TRX-{timezone.localdate():%Y%m%d}-{trx.pk:04d}"
    trx.save(update_fields=["code"])
    total = 0
    for pid, qty in items.items():
        product = products.get(pid)
        if product is None:
            raise ValueError("Ada produk yang tidak ditemukan atau sudah dinonaktifkan.")
        if qty > product.stock:
            raise ValueError(f"Stok {product.name} tidak cukup (sisa {product.stock}).")
        subtotal = product.price * qty
        TransactionDetail.objects.create(transaction=trx, product=product, quantity=qty,
                                         price=product.price, subtotal=subtotal)
        product.stock -= qty
        product.save(update_fields=["stock"])
        StockHistory.objects.create(product=product, change_type="sale", quantity=-qty,
                                    stock_after=product.stock, note=f"Penjualan {trx.code}", created_by=user)
        total += subtotal
    trx.total = total
    trx.save(update_fields=["total"])
    return trx
