import csv

from django.http import HttpResponse
from django.shortcuts import render
from django.db.models import Sum
from django.utils import timezone

from accounts.decorators import role_required
from .models import Expense, Income
from .utils import get_period, sales_qs, summary

owner_only = role_required("owner")


def _csv_response(filename, header, rows):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response.write("\ufeff")  # agar terbaca benar di Excel
    writer = csv.writer(response)
    writer.writerow(header)
    writer.writerows(rows)
    return response


@owner_only
def sales_report(request):
    start, end = get_period(request)
    transactions = sales_qs(start, end).select_related("cashier")
    total = transactions.aggregate(s=Sum("total"))["s"] or 0
    if request.GET.get("export") == "csv":
        rows = [[t.code, timezone.localtime(t.created_at).strftime("%Y-%m-%d %H:%M"), t.cashier.username,
                 t.get_payment_method_display(), t.total] for t in transactions]
        rows.append(["", "", "", "TOTAL", total])
        return _csv_response(f"laporan-penjualan-{start}-{end}.csv",
                             ["Kode", "Waktu", "Kasir", "Pembayaran", "Total"], rows)
    return render(request, "owner/sales_report.html",
                  {"transactions": transactions, "total": total, "start": start, "end": end})


@owner_only
def cashflow(request):
    start, end = get_period(request)
    rows = []
    for t in sales_qs(start, end):
        rows.append({"date": timezone.localtime(t.created_at).date(), "desc": f"Penjualan {t.code}", "masuk": t.total, "keluar": 0})
    for i in Income.objects.filter(date__range=(start, end)):
        rows.append({"date": i.date, "desc": f"Pemasukan lain: {i.description}", "masuk": i.amount, "keluar": 0})
    for e in Expense.objects.filter(date__range=(start, end)):
        rows.append({"date": e.date, "desc": f"{e.get_category_display()}: {e.description}", "masuk": 0, "keluar": e.amount})
    rows.sort(key=lambda r: r["date"])
    data = summary(start, end)
    if request.GET.get("export") == "csv":
        csv_rows = [[r["date"], r["desc"], r["masuk"], r["keluar"]] for r in rows]
        csv_rows.append(["", "TOTAL", data["total_income"], data["total_expense"]])
        return _csv_response(f"arus-kas-{start}-{end}.csv", ["Tanggal", "Keterangan", "Masuk", "Keluar"], csv_rows)
    return render(request, "owner/cashflow.html", {"rows": rows, "s": data, "start": start, "end": end})


@owner_only
def profit_loss(request):
    start, end = get_period(request)
    data = summary(start, end)
    expense_by_cat = (Expense.objects.filter(date__range=(start, end)).values("category")
                      .annotate(total=Sum("amount")).order_by("-total"))
    labels = dict(Expense.CATEGORIES)
    breakdown = [{"name": labels.get(r["category"], r["category"]), "total": r["total"]} for r in expense_by_cat]
    return render(request, "owner/profit_loss.html", {"s": data, "breakdown": breakdown, "start": start, "end": end})
