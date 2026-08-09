from django.contrib import admin

from .models import Enquiry, EnquiryNote


class EnquiryNoteInline(admin.TabularInline):
    model = EnquiryNote
    extra = 0
    readonly_fields = ("author", "created_at")


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "status", "assigned_to", "created_at")
    list_filter = ("status", "project_type", "budget_range")
    search_fields = ("name", "email", "phone")
    inlines = [EnquiryNoteInline]
