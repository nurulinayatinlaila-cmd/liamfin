from functools import wraps
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import render

ROLE_HOME = {"kasir": "kasir_dashboard", "admin": "admin_dashboard", "owner": "owner_dashboard"}


def role_required(*roles):
    """Batasi view hanya untuk role tertentu. Belum login -> ke halaman login."""
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.role not in roles:
                return render(request, "accounts/403.html", status=403)
            return view(request, *args, **kwargs)
        return wrapper
    return decorator
