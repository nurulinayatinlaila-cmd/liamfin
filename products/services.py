from django.db import transaction
from .models import Product, StockHistory


@transaction.atomic
def apply_stock(product_id, kind, quantity, note, user):
    """Ubah stok + catat riwayat dalam satu transaksi database."""
    product = Product.objects.select_for_update().get(pk=product_id)
    if kind == "in":
        product.stock += quantity
        delta = quantity
    else:
        if quantity > product.stock:
            raise ValueError(f"Stok {product.name} hanya {product.stock}, tidak bisa dikurangi {quantity}.")
        product.stock -= quantity
        delta = -quantity
    product.save(update_fields=["stock"])
    StockHistory.objects.create(product=product, change_type=kind, quantity=delta,
                                stock_after=product.stock, note=note, created_by=user)
    return product
