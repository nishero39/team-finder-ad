from django.core.paginator import Paginator

from .constants import PAGE_SIZE


def paginate(request, queryset, per_page=PAGE_SIZE):
    page = Paginator(queryset, per_page).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    query = params.urlencode()
    return {"page_obj": page, "query_prefix": f"{query}&" if query else ""}
