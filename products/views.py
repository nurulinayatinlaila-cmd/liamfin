from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from .forms import CategoryForm, ProductForm, StockForm
from .models import Category, Product, StockHistory
from .services import apply_stock

admin_only = role_required("admin")


@admin_only
def product_list(request):
    q = request.GET.get("q", "").strip()
    products = Product.objects.select_related("category")
    if q:
        products = products.filter(name__icontains=q)
    return render(request, "admin/product_list.html", {"products": products, "q": q})


@admin_only
def product_add(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        product = form.save()
        if product.stock > 0:
            StockHistory.objects.create(product=product, change_type="initial", quantity=product.stock,
                                        stock_after=product.stock, note="Stok awal", created_by=request.user)
        messages.success(request, "Produk berhasil ditambahkan.")
        return redirect("product_list")
    return render(request, "form.html", {"form": form, "title": "Tambah produk", "back": "product_list"})


@admin_only
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, "Produk berhasil diperbarui.")
        return redirect("product_list")
    return render(request, "form.html", {"form": form, "title": f"Edit {product.name}", "back": "product_list",
                                         "hint": "Untuk mengubah stok, gunakan menu Kelola Stok."})


@admin_only
@require_POST
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    try:
        product.delete()
        messages.success(request, "Produk dihapus.")
    except ProtectedError:
        product.is_active = False
        product.save(update_fields=["is_active"])
        messages.warning(request, "Produk sudah pernah terjual sehingga tidak bisa dihapus. Produk dinonaktifkan agar riwayat transaksi tetap utuh.")
    return redirect("product_list")


@admin_only
def category_list(request):
    form = CategoryForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Kategori ditambahkan.")
        return redirect("category_list")
    return render(request, "admin/category_list.html", {"form": form, "categories": Category.objects.all()})


@admin_only
@require_POST
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    try:
        category.delete()
        messages.success(request, "Kategori dihapus.")
    except ProtectedError:
        messages.error(request, "Kategori masih dipakai produk. Pindahkan atau hapus produknya terlebih dahulu.")
    return redirect("category_list")


@admin_only
def stock_adjust(request):
    initial = {"product": request.GET.get("produk")}
    form = StockForm(request.POST or None, initial=initial)
    if form.is_valid():
        d = form.cleaned_data
        try:
            product = apply_stock(d["product"].pk, d["kind"], d["quantity"], d["note"], request.user)
            messages.success(request, f"Stok {product.name} sekarang {product.stock}.")
            return redirect("stock_history")
        except ValueError as e:
            form.add_error(None, str(e))
    return render(request, "form.html", {"form": form, "title": "Kelola stok", "back": "product_list"})


@admin_only
def stock_history(request):
    histories = StockHistory.objects.select_related("product", "created_by")[:200]
    return render(request, "admin/stock_history.html", {"histories": histories})
