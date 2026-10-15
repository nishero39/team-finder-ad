from django.core.paginator import Paginator


def paginate(request, queryset):
    page = Paginator(queryset, 12).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    query = params.urlencode()
    return {"page_obj": page, "query_prefix": f"{query}&" if query else ""}
