from django.contrib import admin

from .models import ContentEngagement, PageView


@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    list_display = ("path", "referrer_domain", "created_at")
    list_filter = ("created_at",)


@admin.register(ContentEngagement)
class ContentEngagementAdmin(admin.ModelAdmin):
    list_display = ("content_type", "object_id", "view_count")
