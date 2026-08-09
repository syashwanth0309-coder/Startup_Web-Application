from django.core.exceptions import ValidationError
from django.db import models


class TimeStampedModel(models.Model):
    """Adds created_at / updated_at to any model that inherits it."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class PublishableModel(TimeStampedModel):
    """
    Shared visibility/ordering behaviour for every content type that the
    admin's Content Management page controls (projects, services, gallery
    items, blog posts, testimonials). Centralising this avoids re-building
    the same status/order/featured logic five times (see DRY requirement).
    """

    STATUS_DRAFT = "draft"
    STATUS_PUBLISHED = "published"
    STATUS_HIDDEN = "hidden"
    STATUS_CHOICES = [
        (STATUS_DRAFT, "Draft"),
        (STATUS_PUBLISHED, "Published"),
        (STATUS_HIDDEN, "Hidden"),
    ]

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_DRAFT, db_index=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    display_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        abstract = True
        ordering = ["display_order", "-created_at"]

    @property
    def is_visible(self):
        return self.status == self.STATUS_PUBLISHED


class SiteSettingsManager(models.Manager):
    def current(self):
        obj, _ = self.get_or_create(pk=1)
        return obj


class SiteSettings(models.Model):
    """
    Singleton table backing the centralized configuration described in the
    spec: company info, contact details, social links, and theme colors.
    Everything here is editable from /panel/content/ without touching code.
    """

    # Branding
    company_name = models.CharField(max_length=150, default="Studio Verve Interiors")
    tagline = models.CharField(max_length=200, blank=True, default="Interiors that feel like you")
    logo = models.ImageField(upload_to="branding/", blank=True, null=True)
    favicon = models.ImageField(upload_to="branding/", blank=True, null=True)

    # About content
    about_description = models.TextField(blank=True)
    mission = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    values = models.TextField(blank=True, help_text="One value per line")
    history = models.TextField(blank=True)

    # Contact
    phone_number = models.CharField(max_length=30, blank=True)
    whatsapp_number = models.CharField(max_length=30, blank=True)
    email_address = models.EmailField(blank=True)
    company_address = models.TextField(blank=True)
    google_maps_url = models.URLField(blank=True)

    # Social
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)

    # Theme (design tokens — see static/css/tokens.css for defaults)
    primary_color = models.CharField(max_length=7, default="#6C3CE9")
    secondary_color = models.CharField(max_length=7, default="#FFFFFF")
    accent_color = models.CharField(max_length=7, default="#8B5CF6")

    # Footer / SEO fallback
    footer_text = models.CharField(max_length=250, blank=True)
    default_seo_title = models.CharField(max_length=70, blank=True)
    default_seo_description = models.CharField(max_length=160, blank=True)

    objects = SiteSettingsManager()

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def save(self, *args, **kwargs):
        self.pk = 1  # enforce singleton
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass  # singleton row is never deleted

    def __str__(self):
        return "Site Settings"


class SectionToggle(models.Model):
    """
    Controls which homepage sections are shown and how many items each
    displays — the admin-managed equivalent of the spec's:
        Hero: ON, Projects: ON (limit 6), Videos: OFF ...
    """

    SECTION_CHOICES = [
        ("hero", "Hero"),
        ("services", "Services"),
        ("projects", "Projects"),
        ("gallery", "Gallery / Images"),
        ("videos", "Videos"),
        ("blog", "Blog"),
        ("testimonials", "Testimonials"),
        ("about", "About"),
        ("contact", "Contact"),
    ]

    section_key = models.CharField(max_length=20, choices=SECTION_CHOICES, unique=True)
    is_enabled = models.BooleanField(default=True)
    display_limit = models.PositiveSmallIntegerField(default=6)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.get_section_key_display()} ({'ON' if self.is_enabled else 'OFF'}, limit {self.display_limit})"


class AdminAuditLog(models.Model):
    """Lightweight audit trail for admin/content-changing actions (see §31 logging)."""

    user = models.ForeignKey("accounts.User", on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    path = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["-created_at"])]

    def __str__(self):
        return f"{self.user} - {self.action} @ {self.created_at:%Y-%m-%d %H:%M}"
