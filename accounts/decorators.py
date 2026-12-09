"""
Role decorators. Use them on any view that needs a logged-in user of a given role.

    @student_required   -> students only
    @club_required      -> clubs AND the admin (the BDE is a club too, it posts)
    @admin_required     -> the admin only (approving posts, review queue)

Anonymous visitors are sent to the login page. A logged-in user with the wrong
role gets the 403 page.
"""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapper

    return decorator


student_required = role_required("student")
club_required = role_required("club", "admin")
admin_required = role_required("admin")
