from django.contrib import admin

from .models import Testimonial


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "rating", "status", "is_featured", "created_at")
    list_editable = ("status", "is_featured")
    list_filter = ("status", "is_featured", "rating")
