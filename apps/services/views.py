from django.views.generic import DetailView, ListView

from .models import Service


class ServiceListView(ListView):
    model = Service
    template_name = "public/services.html"
    context_object_name = "services"
    paginate_by = 12

    def get_queryset(self):
        return Service.objects.filter(status=Service.STATUS_PUBLISHED)


class ServiceDetailView(DetailView):
    model = Service
    template_name = "public/service_detail.html"
    context_object_name = "service"
    slug_field = "slug"

    def get_queryset(self):
        return Service.objects.filter(status=Service.STATUS_PUBLISHED)
