from django.db import models
from django.urls import reverse

from apps.core.models import PublishableModel, TimeStampedModel


class ProjectCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    class Meta:
        verbose_name_plural = "Project categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Project(PublishableModel):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    description = models.TextField()
    location = models.CharField(max_length=150, blank=True)
    category = models.ForeignKey(ProjectCategory, on_delete=models.SET_NULL, null=True, related_name="projects")
    completion_date = models.DateField(null=True, blank=True)
    cover_image = models.ImageField(upload_to="projects/covers/")

    class Meta(PublishableModel.Meta):
        indexes = [models.Index(fields=["slug"]), models.Index(fields=["category"])]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("projects:detail", kwargs={"slug": self.slug})


class ProjectImage(TimeStampedModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="projects/gallery/")
    caption = models.CharField(max_length=200, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.project.title} - image {self.pk}"


class ProjectVideo(TimeStampedModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="videos")
    title = models.CharField(max_length=200, blank=True)
    video_file = models.FileField(upload_to="projects/videos/", blank=True, null=True)
    video_url = models.URLField(blank=True, help_text="YouTube/Vimeo embed link, if not self-hosting")
    thumbnail = models.ImageField(upload_to="projects/video_thumbs/", blank=True, null=True)

    def __str__(self):
        return self.title or f"{self.project.title} - video {self.pk}"
