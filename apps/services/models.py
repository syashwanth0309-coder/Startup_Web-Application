from django.db import models
from django.urls import reverse

from apps.core.models import PublishableModel


class Service(PublishableModel):
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True)
    description = models.TextField()
    image = models.ImageField(upload_to="services/")
    icon = models.CharField(max_length=50, blank=True, help_text="Icon class name or emoji, e.g. 'home' / 'sofa'")
    starting_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta(PublishableModel.Meta):
        indexes = [models.Index(fields=["slug"])]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("services:detail", kwargs={"slug": self.slug})
