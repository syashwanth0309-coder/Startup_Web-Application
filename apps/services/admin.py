from django.contrib import admin

from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "is_featured", "display_order", "starting_price")
    list_editable = ("status", "is_featured", "display_order")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")
    list_filter = ("status", "is_featured")
