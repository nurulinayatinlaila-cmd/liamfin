from django.contrib import admin
from .models import Transaction, TransactionDetail

admin.site.register([Transaction, TransactionDetail])
