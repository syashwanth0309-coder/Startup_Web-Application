from django.contrib.sitemaps import Sitemap

from apps.blog.models import BlogPost
from apps.projects.models import Project
from apps.services.models import Service


class ServiceSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return Service.objects.filter(status=Service.STATUS_PUBLISHED)

    def lastmod(self, obj):
        return obj.updated_at


class ProjectSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return Project.objects.filter(status=Project.STATUS_PUBLISHED)

    def lastmod(self, obj):
        return obj.updated_at


class BlogSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    def items(self):
        return BlogPost.objects.filter(status=BlogPost.STATUS_PUBLISHED)

    def lastmod(self, obj):
        return obj.updated_at
