from django.contrib import admin

from .models import GalleryImage, GalleryVideo, MediaCategory


@admin.register(GalleryImage)
class GalleryImageAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "is_featured", "display_order")
    list_editable = ("status", "is_featured", "display_order")
    list_filter = ("status", "is_featured", "category")
    search_fields = ("title", "description")


@admin.register(GalleryVideo)
class GalleryVideoAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "is_featured", "display_order")
    list_editable = ("status", "is_featured", "display_order")
    list_filter = ("status", "is_featured", "category")


@admin.register(MediaCategory)
class MediaCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
