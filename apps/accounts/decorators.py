"""
Authentication decorators for view protection.
"""
from functools import wraps
from django.http import HttpResponseRedirect


def login_required(view_func):
    """Redirect to login if no authenticated user on request."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.current_user:
            return HttpResponseRedirect(f'/accounts/login/?next={request.path}')
        return view_func(request, *args, **kwargs)
    return wrapper


def admin_required(view_func):
    """Redirect to login if user is not an admin."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.current_user:
            return HttpResponseRedirect(f'/accounts/login/?next={request.path}')
        if request.current_user.get('role') != 'admin':
            from django.http import HttpResponseForbidden
            return HttpResponseForbidden('Access denied.')
        return view_func(request, *args, **kwargs)
    return wrapper
