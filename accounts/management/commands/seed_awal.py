import os

from django.core.management.base import BaseCommand

from accounts.models import User
from products.models import Category


class Command(BaseCommand):
    help = "Membuat akun awal (kasir, admin, owner) dan kategori dasar. Aman dijalankan berulang."

    def handle(self, *args, **options):
        akun = [("kasir", "SEED_KASIR_PASSWORD", "kasir123"),
                ("admin", "SEED_ADMIN_PASSWORD", "admin123"),
                ("owner", "SEED_OWNER_PASSWORD", "owner123")]
        for role, env, default in akun:
            user, created = User.objects.get_or_create(username=role, defaults={"role": role})
            if created:
                user.set_password(os.environ.get(env, default))
                user.is_staff = role == "admin"
                user.save()
                self.stdout.write(self.style.SUCCESS(f"Akun dibuat: {role}"))
            else:
                self.stdout.write(f"Akun {role} sudah ada, dilewati.")
        for nama in ["Buket Bunga Segar", "Buket Snack", "Buket Uang", "Hadiah & Aksesoris"]:
            Category.objects.get_or_create(name=nama)
