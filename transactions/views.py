from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required
from finance.models import Expense, Income
from products.models import Product
from .forms import ExpenseForm, OtherIncomeForm
from .models import Transaction
from .services import create_sale

kasir_only = role_required("kasir")


@kasir_only
def sale_new(request):
    products = Product.objects.filter(is_active=True, stock__gt=0).select_related("category")
    if request.method == "POST":
        items = {}
        for key, value in request.POST.items():
            if key.startswith("qty_"):
                try:
                    qty = int(value or 0)
                    pid = int(key[4:])
                except ValueError:
                    continue
                if qty > 0:
                    items[pid] = qty
        method = request.POST.get("payment_method", "tunai")
        if method not in dict(Transaction.PAYMENT):
            method = "tunai"
        try:
            trx = create_sale(request.user, items, method)
            messages.success(request, f"Transaksi {trx.code} berhasil disimpan.")
            return redirect("sale_receipt", pk=trx.pk)
        except ValueError as e:
            messages.error(request, str(e))
    return render(request, "kasir/sale_form.html", {"products": products, "payments": Transaction.PAYMENT})


@kasir_only
def sale_history(request):
    transactions = Transaction.objects.select_related("cashier")
    date = request.GET.get("tanggal")
    if date:
        transactions = transactions.filter(created_at__date=date)
    return render(request, "kasir/history.html",
                  {"transactions": transactions[:200], "date": date,
                   "total": transactions.filter(status="berhasil").aggregate(s=Sum("total"))["s"] or 0})


@kasir_only
def sale_receipt(request, pk):
    trx = get_object_or_404(Transaction.objects.prefetch_related("details__product"), pk=pk)
    return render(request, "kasir/receipt.html", {"trx": trx})


@kasir_only
def expense_list(request):
    form = ExpenseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        expense = form.save(commit=False)
        expense.created_by = request.user
        expense.save()
        messages.success(request, "Pengeluaran dicatat.")
        return redirect("expense_list")
    return render(request, "kasir/expense_list.html",
                  {"form": form, "expenses": Expense.objects.all()[:100]})


@kasir_only
def income_list(request):
    form = OtherIncomeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        income = form.save(commit=False)
        income.created_by = request.user
        income.save()
        messages.success(request, "Pemasukan lain dicatat.")
        return redirect("income_list")
    return render(request, "kasir/income_list.html",
                  {"form": form, "incomes": Income.objects.all()[:100]})
