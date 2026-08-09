from django.shortcuts import render
from django.views.decorators.http import require_GET

from apps.blog.models import BlogPost
from apps.media_manager.models import GalleryImage, GalleryVideo
from apps.projects.models import Project
from apps.services.models import Service
from apps.testimonials.models import Testimonial
from .models import SectionToggle, SiteSettings


def _limit_for(section_key, default=6):
    toggle = SectionToggle.objects.filter(section_key=section_key).first()
    if toggle and not toggle.is_enabled:
        return None  # section disabled entirely
    return toggle.display_limit if toggle else default


def home(request):
    context = {}

    services_limit = _limit_for("services")
    if services_limit is not None:
        context["services"] = Service.objects.filter(status=Service.STATUS_PUBLISHED)[:services_limit]

    projects_limit = _limit_for("projects")
    if projects_limit is not None:
        context["projects"] = (
            Project.objects.filter(status=Project.STATUS_PUBLISHED).select_related("category")[:projects_limit]
        )

    gallery_limit = _limit_for("gallery")
    if gallery_limit is not None:
        context["gallery_images"] = GalleryImage.objects.filter(status=GalleryImage.STATUS_PUBLISHED)[:gallery_limit]

    videos_limit = _limit_for("videos")
    if videos_limit is not None:
        context["gallery_videos"] = GalleryVideo.objects.filter(status=GalleryVideo.STATUS_PUBLISHED)[:videos_limit]

    blog_limit = _limit_for("blog")
    if blog_limit is not None:
        context["blog_posts"] = BlogPost.objects.filter(status=BlogPost.STATUS_PUBLISHED).select_related("category")[:blog_limit]

    testimonials_limit = _limit_for("testimonials")
    if testimonials_limit is not None:
        context["testimonials"] = Testimonial.objects.filter(
            status=Testimonial.STATUS_APPROVED
        )[:testimonials_limit]

    context["section_toggles"] = {t.section_key: t for t in SectionToggle.objects.all()}
    return render(request, "public/home.html", context)


def about(request):
    settings_obj = SiteSettings.objects.current()
    values_list = [v.strip() for v in settings_obj.values.splitlines() if v.strip()]
    return render(request, "public/about.html", {"settings": settings_obj, "values_list": values_list})


@require_GET
def robots_txt(request):
    lines = ["User-agent: *", "Disallow: /panel/", "Disallow: /admin/", "Disallow: /accounts/", "", "Sitemap: /sitemap.xml"]
    return render(request, "robots.txt", {"lines": lines}, content_type="text/plain")
