from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods, require_safe

from team_finder.pagination import paginate

from .forms import LoginForm, ProfileForm, RegistrationForm
from .models import User


@require_http_methods(["GET", "POST"])
def register(request):
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("users:login")
    return render(request, "users/register.html", {"form": form})


@require_http_methods(["GET", "POST"])
def sign_in(request):
    form = LoginForm(request, request.POST or None)
    if form.is_valid():
        login(request, form.user)
        return redirect("projects:list")
    return render(request, "users/login.html", {"form": form})


@require_http_methods(["GET", "POST"])
def sign_out(request):
    logout(request)
    return redirect("projects:list")


@require_safe
def participants(request):
    users = User.objects.all()
    active_filter = ""
    if request.user.is_authenticated:
        filters = {
            "owners-of-favorite-projects": {"owned_projects__interested_users": request.user},
            "owners-of-participating-projects": {"owned_projects__participants": request.user},
            "interested-in-my-projects": {"favorites__owner": request.user},
            "participants-of-my-projects": {"participated_projects__owner": request.user},
        }
        selected = request.GET.get("filter", "")
        if selected in filters:
            active_filter = selected
            users = users.filter(**filters[selected]).distinct()
    context = {"participants": users, "active_filter": active_filter}
    context.update(paginate(request, users))
    return render(request, "users/participants.html", context)


@ensure_csrf_cookie
@require_safe
def detail(request, user_id):
    user = get_object_or_404(
        User.objects.prefetch_related("owned_projects__participants"), pk=user_id
    )
    return render(request, "users/user-details.html", {"user": user})


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user,
    )
    if form.is_valid():
        form.save()
        return redirect("users:detail", user_id=request.user.pk)
    return render(request, "users/edit_profile.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect("users:detail", user_id=user.pk)
    return render(request, "users/change_password.html", {"form": form})
