from django.db import models

from apps.core.models import PublishableModel


class MediaCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    class Meta:
        verbose_name_plural = "Media categories"

    def __str__(self):
        return self.name


class GalleryImage(PublishableModel):
    title = models.CharField(max_length=150)
    image = models.ImageField(upload_to="gallery/images/")
    description = models.TextField(blank=True)
    category = models.ForeignKey(MediaCategory, on_delete=models.SET_NULL, null=True, blank=True)
    alt_text = models.CharField(max_length=200, blank=True, help_text="Accessibility / SEO alt text")

    def __str__(self):
        return self.title


class GalleryVideo(PublishableModel):
    title = models.CharField(max_length=150)
    video_file = models.FileField(upload_to="gallery/videos/", blank=True, null=True)
    video_url = models.URLField(blank=True, help_text="YouTube/Vimeo link — preferred over self-hosted files")
    thumbnail = models.ImageField(upload_to="gallery/video_thumbs/", blank=True, null=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(MediaCategory, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.title
