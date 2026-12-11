from django.db.models import Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.decorators import ROLE_HOME, role_required
from finance.models import Expense
from finance.utils import chart_data, get_period, summary, top_products
from products.models import Category, Product, StockHistory
from transactions.models import Transaction


def home(request):
    if not request.user.is_authenticated:
        return redirect("login")
    return redirect(ROLE_HOME.get(request.user.role, "login"))


@role_required("kasir")
def kasir_dashboard(request):
    today = timezone.localdate()
    todays = Transaction.objects.filter(created_at__date=today)
    ctx = {
        "count": todays.count(),
        "total": todays.aggregate(s=Sum("total"))["s"] or 0,
        "expense": Expense.objects.filter(date=today).aggregate(s=Sum("amount"))["s"] or 0,
        "latest": Transaction.objects.select_related("cashier")[:5],
    }
    return render(request, "kasir/dashboard.html", ctx)


@role_required("admin")
def admin_dashboard(request):
    ctx = {
        "product_count": Product.objects.count(),
        "category_count": Category.objects.count(),
        "low_stock": Product.objects.filter(stock__lte=5, is_active=True),
        "histories": StockHistory.objects.select_related("product")[:6],
    }
    return render(request, "admin/dashboard.html", ctx)


@role_required("owner")
def owner_dashboard(request):
    start, end = get_period(request)
    ctx = {"s": summary(start, end), "top": top_products(start, end), "chart": chart_data(start, end),
           "start": start, "end": end}
    return render(request, "owner/dashboard.html", ctx)
