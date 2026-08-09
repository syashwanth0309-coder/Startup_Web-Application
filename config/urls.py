from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path

from .sitemaps import BlogSitemap, ProjectSitemap, ServiceSitemap

sitemaps = {"projects": ProjectSitemap, "services": ServiceSitemap, "blog": BlogSitemap}

urlpatterns = [
    path("django-admin/", admin.site.urls),  # raw DB admin, super-admin only
    path("ckeditor/", include("ckeditor_uploader.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),

    path("accounts/", include("apps.accounts.urls")),
    path("services/", include("apps.services.urls")),
    path("projects/", include("apps.projects.urls")),
    path("gallery/", include("apps.media_manager.urls")),
    path("blog/", include("apps.blog.urls")),
    path("", include("apps.enquiries.urls")),
    path("testimonials/", include("apps.testimonials.urls")),
    path("panel/", include("apps.dashboard.urls")),
    path("api/v1/", include("config.api_urls")),

    path("", include("apps.core.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

handler400 = "apps.core.error_views.bad_request"
handler403 = "apps.core.error_views.permission_denied"
handler404 = "apps.core.error_views.page_not_found"
handler500 = "apps.core.error_views.server_error"
