from django.views.generic import DetailView, ListView

from .models import Project, ProjectCategory


class ProjectListView(ListView):
    model = Project
    template_name = "public/projects.html"
    context_object_name = "projects"
    paginate_by = 12

    def get_queryset(self):
        qs = Project.objects.filter(status=Project.STATUS_PUBLISHED).select_related("category")
        category_slug = self.request.GET.get("category")
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = ProjectCategory.objects.all()
        ctx["active_category"] = self.request.GET.get("category", "")
        return ctx


class ProjectDetailView(DetailView):
    model = Project
    template_name = "public/project_detail.html"
    context_object_name = "project"
    slug_field = "slug"

    def get_queryset(self):
        return (
            Project.objects.filter(status=Project.STATUS_PUBLISHED)
            .select_related("category")
            .prefetch_related("images", "videos")
        )
