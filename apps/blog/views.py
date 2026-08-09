from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import BlogPost


class BlogListView(ListView):
    model = BlogPost
    template_name = "public/blog_list.html"
    context_object_name = "posts"
    paginate_by = 9

    def get_queryset(self):
        qs = (
            BlogPost.objects.filter(status=BlogPost.STATUS_PUBLISHED)
            .select_related("author", "category")
            .prefetch_related("tags")
        )
        query = self.request.GET.get("q")
        category = self.request.GET.get("category")
        if query:
            qs = qs.filter(Q(title__icontains=query) | Q(content__icontains=query))
        if category:
            qs = qs.filter(category__slug=category)
        return qs.order_by("-published_at")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["query"] = self.request.GET.get("q", "")
        return ctx


class BlogDetailView(DetailView):
    model = BlogPost
    template_name = "public/blog_detail.html"
    context_object_name = "post"
    slug_field = "slug"

    def get_queryset(self):
        return BlogPost.objects.filter(status=BlogPost.STATUS_PUBLISHED).select_related("author", "category")
