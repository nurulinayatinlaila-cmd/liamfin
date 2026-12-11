from django import forms
from accounts.forms import BootstrapMixin
from .models import Category, Product


class CategoryForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]


class ProductForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = ["category", "name", "description", "price", "stock", "is_active"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["is_active"].widget.attrs["class"] = "form-check-input"
        if self.instance.pk:  # stok hanya diubah lewat menu Kelola Stok agar riwayat tercatat
            del self.fields["stock"]

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price <= 0:
            raise forms.ValidationError("Harga harus lebih dari 0.")
        return price


class StockForm(BootstrapMixin, forms.Form):
    product = forms.ModelChoiceField(Product.objects.none(), label="Produk")
    kind = forms.ChoiceField(choices=[("in", "Stok masuk"), ("out", "Stok keluar (rusak/layu/dll)")], label="Jenis")
    quantity = forms.IntegerField(min_value=1, label="Jumlah")
    note = forms.CharField(max_length=200, required=False, label="Catatan")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.all()
