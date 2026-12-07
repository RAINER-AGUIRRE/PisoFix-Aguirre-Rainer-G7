
from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from pcs.services import status_counts, warning_pcs

from .decorators import role_required
from .forms import LoginForm, ProfileForm, RegistrationForm

User = get_user_model()


def home(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())

    return redirect("accounts:login")


def register(request):
    if request.user.is_authenticated:
        return redirect(request.user.get_dashboard_url())

    form = RegistrationForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(
                request,
                f"Welcome to PisoFix, {user.first_name}. Your account is ready.",
            )

            return redirect(user.get_dashboard_url())

        messages.error(
            request,
            "We could not create your account. Fix the highlighted fields and try again.",
        )

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )


class PisoFixLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        # Honour ?next= only if it is safe; otherwise use the role dashboard.
        return (
            self.get_redirect_url()
            or self.request.user.get_dashboard_url()
        )

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(
            self.request,
            f"Welcome back, {form.get_user().display_name}.",
        )

        return response

    def form_invalid(self, form):
        messages.error(
            self.request,
            "Login failed. Check your username and password.",
        )

        return super().form_invalid(form)


@require_POST
def logout_view(request):
    logout(request)

    messages.success(
        request,
        "You have been logged out.",
    )

    return redirect("accounts:login")


@login_required
def dashboard_redirect(request):
    return redirect(request.user.get_dashboard_url())


@role_required(User.Role.OWNER)
def owner_dashboard(request):
    technicians = User.objects.filter(
        role=User.Role.TECHNICIAN,
        is_active=True,
    ).order_by("first_name", "username")

    return render(
        request,
        "accounts/owner_dashboard.html",
        {
            "technicians": technicians,
            "counts": status_counts(request.user),
            "warnings": warning_pcs(request.user),
        },
    )


@role_required(User.Role.TECHNICIAN)
def technician_dashboard(request):
    return render(
        request,
        "accounts/technician_dashboard.html",
        {
            "counts": status_counts(request.user),
            "warnings": warning_pcs(request.user),
        },
    )


@login_required
def profile(request):
    # Always the logged-in user. There is no user ID in the URL to tamper with.
    return render(
        request,
        "accounts/profile.html",
        {"profile_user": request.user},
    )


@login_required
def profile_edit(request):
    is_post = request.method == "POST"

    form = ProfileForm(
        request.POST if is_post else None,
        request.FILES if is_post else None,
        instance=request.user,
    )

    if request.method == "POST":
        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Profile saved.",
            )

            return redirect("accounts:profile")

        messages.error(
            request,
            "Your profile was not saved. Fix the highlighted fields and try again.",
        )

    return render(
        request,
        "accounts/profile_edit.html",
        {"form": form},
    )
