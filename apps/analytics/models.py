from django.db import models


class PageView(models.Model):
    """
    Deliberately minimal: path + timestamp + referrer domain only. No IP,
    no user tracking, no cookies — keeps this "lightweight and
    privacy-conscious" per spec §18.
    """

    path = models.CharField(max_length=255, db_index=True)
    referrer_domain = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        indexes = [models.Index(fields=["path", "created_at"])]


class ContentEngagement(models.Model):
    """Denormalized view counter per content object (blog posts, projects, etc.)."""

    content_type = models.CharField(max_length=50, db_index=True)
    object_id = models.PositiveIntegerField()
    view_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("content_type", "object_id")

    @classmethod
    def increment(cls, content_type: str, object_id: int):
        obj, _ = cls.objects.get_or_create(content_type=content_type, object_id=object_id)
        obj.view_count = models.F("view_count") + 1
        obj.save(update_fields=["view_count"])
