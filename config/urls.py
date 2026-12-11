from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("", include("dashboard.urls")),
    path("produk/", include("products.urls")),
    path("kasir/", include("transactions.urls")),
    path("owner/", include("finance.urls")),
]
