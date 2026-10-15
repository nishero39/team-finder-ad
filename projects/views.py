from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Exists, OuterRef
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from team_finder.pagination import paginate

from .forms import ProjectForm
from .models import Project


def project_queryset(request):
    projects = Project.objects.select_related("owner").prefetch_related("participants")
    if request.user.is_authenticated:
        projects = projects.annotate(
            is_favorite=Exists(request.user.favorites.filter(pk=OuterRef("pk")))
        )
    return projects


@ensure_csrf_cookie
@require_safe
def project_list(request):
    projects = project_queryset(request)
    context = {"projects": projects}
    context.update(paginate(request, projects))
    return render(request, "projects/project_list.html", context)


@login_required
@ensure_csrf_cookie
@require_safe
def favorites(request):
    projects = project_queryset(request).filter(interested_users=request.user)
    return render(request, "projects/favorite_projects.html", {"projects": projects})


@ensure_csrf_cookie
@require_safe
def detail(request, pk):
    project = get_object_or_404(project_queryset(request), pk=pk)
    return render(request, "projects/project-details.html", {"project": project})


@login_required
@require_http_methods(["GET", "POST"])
def create_project(request):
    form = ProjectForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            project.participants.add(request.user)
        return redirect("projects:detail", pk=project.pk)
    return render(request, "projects/create-project.html", {"form": form, "is_edit": False})


@login_required
@require_http_methods(["GET", "POST"])
def edit_project(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        raise PermissionDenied
    form = ProjectForm(request.POST if request.method == "POST" else None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("projects:detail", pk=project.pk)
    return render(request, "projects/create-project.html", {"form": form, "is_edit": True})


@login_required
@require_POST
def complete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return JsonResponse({"status": "error", "message": "Нет доступа."}, status=403)
    changed = Project.objects.filter(pk=pk, status=Project.Status.OPEN).update(
        status=Project.Status.CLOSED
    )
    if not changed:
        return JsonResponse({"status": "error", "message": "Проект уже закрыт."}, status=400)
    return JsonResponse({"status": "ok", "project_status": "closed"})


@login_required
@require_POST
def toggle_favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    with transaction.atomic():
        user = get_user_model().objects.select_for_update().get(pk=request.user.pk)
        favorited = not user.favorites.filter(pk=pk).exists()
        if favorited:
            user.favorites.add(project)
        else:
            user.favorites.remove(project)
    return JsonResponse({"status": "ok", "favorited": favorited})


@login_required
@require_POST
def toggle_participate(request, pk):
    with transaction.atomic():
        project = get_object_or_404(Project.objects.select_for_update(), pk=pk)
        if project.owner_id == request.user.pk:
            return JsonResponse(
                {"status": "error", "message": "Автор уже является участником проекта."}, status=403
            )
        participant = not project.participants.filter(pk=request.user.pk).exists()
        if participant:
            project.participants.add(request.user)
        else:
            project.participants.remove(request.user)
        participants_count = project.participants.count()
    return JsonResponse(
        {"status": "ok", "participant": participant, "participants_count": participants_count}
    )
