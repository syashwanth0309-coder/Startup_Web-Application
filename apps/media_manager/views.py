from django.views.generic import ListView

from .models import GalleryImage, GalleryVideo


class GalleryView(ListView):
    """
    Combined gallery page. Videos are NOT eagerly loaded with their file
    bytes here — only URLs/thumbnails — and the template lazy-loads the
    actual <video>/<iframe> src on interaction, per spec §10.
    """

    template_name = "public/gallery.html"
    context_object_name = "images"
    paginate_by = 16

    def get_queryset(self):
        return GalleryImage.objects.filter(status=GalleryImage.STATUS_PUBLISHED).select_related("category")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["videos"] = GalleryVideo.objects.filter(status=GalleryVideo.STATUS_PUBLISHED).select_related("category")
        return ctx
