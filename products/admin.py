from django.contrib import admin
from .models import Category, Product, StockHistory

admin.site.register([Category, Product, StockHistory])
