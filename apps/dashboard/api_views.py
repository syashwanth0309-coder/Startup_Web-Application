from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from apps.accounts.permissions import IsContentManager, IsEnquiryManager
from apps.blog.models import BlogPost
from apps.enquiries.models import Enquiry
from apps.projects.models import Project
from apps.services.models import Service


@api_view(["GET"])
@permission_classes([IsContentManager])
def admin_search(request):
    """
    Database-level search across the admin's main content types (spec §19)
    — never loads full tables into the browser, just matched rows.
    """
    query = request.query_params.get("q", "").strip()
    content_type = request.query_params.get("type", "all")
    results = []

    if len(query) < 2:
        return Response({"results": []})

    if content_type in ("all", "projects"):
        for p in Project.objects.filter(title__icontains=query)[:10]:
            results.append({"type": "project", "id": p.id, "label": p.title, "url": p.get_absolute_url()})

    if content_type in ("all", "services"):
        for s in Service.objects.filter(name__icontains=query)[:10]:
            results.append({"type": "service", "id": s.id, "label": s.name, "url": s.get_absolute_url()})

    if content_type in ("all", "blog"):
        for b in BlogPost.objects.filter(title__icontains=query)[:10]:
            results.append({"type": "blog", "id": b.id, "label": b.title, "url": b.get_absolute_url()})

    if content_type in ("all", "enquiries") and request.user.is_enquiry_manager:
        for e in Enquiry.objects.filter(name__icontains=query)[:10]:
            results.append({"type": "enquiry", "id": e.id, "label": f"{e.name} ({e.email})", "url": f"/panel/enquiries/{e.id}/"})

    return Response({"results": results})


@api_view(["GET"])
@permission_classes([IsEnquiryManager])
def dashboard_stats(request):
    return Response(
        {
            "total_enquiries": Enquiry.objects.count(),
            "pending_enquiries": Enquiry.objects.filter(status=Enquiry.STATUS_IN_QUEUE).count(),
            "active_projects": Project.objects.filter(status=Project.STATUS_PUBLISHED).count(),
            "published_blogs": BlogPost.objects.filter(status=BlogPost.STATUS_PUBLISHED).count(),
        }
    )
