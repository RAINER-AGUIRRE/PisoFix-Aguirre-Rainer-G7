from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def role_required(role):
    """Allow only logged-in users with the given role.

    Logged-out users go to the login page. Users with another role are sent
    back to their own dashboard, so a typed URL never opens someone else's page.
    """

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role != role:
                messages.error(request, "That page is for a different role. You were returned to your dashboard.")
                return redirect(request.user.get_dashboard_url())
            return view(request, *args, **kwargs)

        return wrapper

    return decorator
