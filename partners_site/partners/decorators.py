from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.models import User


def admin_required(view_func):
    """Декоратор: доступ только для администраторов"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_superuser:
            messages.error(request, "Доступ запрещён. Требуются права администратора.")
            return redirect('partner_list')
        return view_func(request, *args, **kwargs)
    return wrapper


def manager_or_admin(view_func):
    """Декоратор: доступ для менеджеров и администраторов"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper