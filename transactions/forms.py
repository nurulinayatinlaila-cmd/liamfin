from django import forms
from django.utils import timezone

from accounts.forms import BootstrapMixin, DateInput
from finance.models import Expense, Income


class ExpenseForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["date", "category", "description", "amount"]
        widgets = {"date": DateInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["date"].initial = timezone.localdate

    def clean_amount(self):
        if self.cleaned_data["amount"] <= 0:
            raise forms.ValidationError("Nominal harus lebih dari 0.")
        return self.cleaned_data["amount"]


class OtherIncomeForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Income
        fields = ["date", "description", "amount"]
        widgets = {"date": DateInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["date"].initial = timezone.localdate

    def clean_amount(self):
        if self.cleaned_data["amount"] <= 0:
            raise forms.ValidationError("Nominal harus lebih dari 0.")
        return self.cleaned_data["amount"]
