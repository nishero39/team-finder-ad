from django.db.models import Exists, OuterRef

from .models import Project


def project_queryset(request):
    projects = Project.objects.select_related("owner").prefetch_related("participants")
    if request.user.is_authenticated:
        projects = projects.annotate(
            is_favorite=Exists(request.user.favorites.filter(pk=OuterRef("pk")))
        )
    return projects
