from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

admin.site.register(User, UserAdmin)
UserAdmin.fieldsets += (("Role Liam Florist", {"fields": ("role",)}),)
UserAdmin.add_fieldsets += ((None, {"fields": ("role",)}),)
