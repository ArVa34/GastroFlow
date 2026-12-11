from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

STUDIO_GROUP = "Studio members"


def is_staff_user(user):
    return user.is_authenticated and user.is_staff


def is_studio_member(user):
    if not user.is_authenticated:
        return False
    # Staff can open every page, Studio included
    return user.is_staff or user.groups.filter(name=STUDIO_GROUP).exists()


def studio_required(view_func):
    """Visitors go to the login page; logged-in users without Studio access get 403."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_studio_member(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper


def staff_required(view_func):
    """Visitors go to the login page; logged-in users who aren't staff get 403."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_staff_user(request.user):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper