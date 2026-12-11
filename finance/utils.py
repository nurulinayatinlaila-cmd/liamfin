from datetime import date, timedelta

from django.db.models import Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from transactions.models import Transaction, TransactionDetail
from .models import Expense, Income


def get_period(request):
    """Ambil periode dari ?start=&end= ; default: awal bulan ini s/d hari ini."""
    today = timezone.localdate()

    def parse(value, default):
        try:
            return date.fromisoformat(value)
        except (TypeError, ValueError):
            return default

    start = parse(request.GET.get("start"), today.replace(day=1))
    end = parse(request.GET.get("end"), today)
    if start > end:
        start, end = end, start
    return start, end


def sales_qs(start, end):
    """Transaksi penjualan BERHASIL pada periode. Satu-satunya sumber angka penjualan."""
    return Transaction.objects.filter(status="berhasil", created_at__date__range=(start, end))


def _sum(qs, field="amount"):
    return qs.aggregate(s=Sum(field))["s"] or 0


def summary(start, end):
    sales = sales_qs(start, end)
    income_other = _sum(Income.objects.filter(date__range=(start, end)))
    total_sales = _sum(sales, "total")
    total_expense = _sum(Expense.objects.filter(date__range=(start, end)))
    total_income = total_sales + income_other   # penjualan (Transaction) + pemasukan lain (Income): tanpa duplikasi
    return {
        "trx_count": sales.count(),
        "total_sales": total_sales,
        "income_other": income_other,
        "total_income": total_income,
        "total_expense": total_expense,
        "surplus": total_income - total_expense,
    }


def top_products(start, end, limit=5):
    return (TransactionDetail.objects
            .filter(transaction__status="berhasil", transaction__created_at__date__range=(start, end))
            .values("product__name").annotate(qty=Sum("quantity"), omzet=Sum("subtotal"))
            .order_by("-qty")[:limit])


def chart_data(start, end):
    sales = {r["d"]: r["t"] for r in sales_qs(start, end).annotate(d=TruncDate("created_at")).values("d").annotate(t=Sum("total"))}
    other = {r["date"]: r["t"] for r in Income.objects.filter(date__range=(start, end)).values("date").annotate(t=Sum("amount"))}
    exp = {r["date"]: r["t"] for r in Expense.objects.filter(date__range=(start, end)).values("date").annotate(t=Sum("amount"))}
    labels, incomes, expenses = [], [], []
    day = start
    while day <= end and len(labels) < 400:
        labels.append(day.strftime("%d/%m"))
        incomes.append(float(sales.get(day, 0)) + float(other.get(day, 0)))
        expenses.append(float(exp.get(day, 0)))
        day += timedelta(days=1)
    return {"labels": labels, "income": incomes, "expense": expenses}
