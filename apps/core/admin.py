from django.contrib import admin

from .models import AdminAuditLog, SectionToggle, SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()


@admin.register(SectionToggle)
class SectionToggleAdmin(admin.ModelAdmin):
    list_display = ("section_key", "is_enabled", "display_limit", "display_order")
    list_editable = ("is_enabled", "display_limit", "display_order")


@admin.register(AdminAuditLog)
class AdminAuditLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "path", "ip_address", "created_at")
    readonly_fields = [f.name for f in AdminAuditLog._meta.fields]

    def has_add_permission(self, request):
        return False
