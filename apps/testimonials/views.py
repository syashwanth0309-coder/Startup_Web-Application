from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.generic import CreateView
from django.urls import reverse_lazy

from apps.accounts.permissions import content_manager_required
from .forms import TestimonialForm
from .models import Testimonial


class TestimonialCreateView(CreateView):
    model = Testimonial
    form_class = TestimonialForm
    template_name = "public/testimonial_submit.html"
    success_url = reverse_lazy("testimonials:thank_you")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Thanks for the review — it'll appear once approved.")
        return response


def thank_you(request):
    return render(request, "public/testimonial_thank_you.html")


@content_manager_required
def moderate_list(request):
    testimonials = Testimonial.objects.select_related("project").all()
    return render(request, "admin_panel/testimonials_list.html", {"testimonials": testimonials})


@content_manager_required
def moderate_action(request, pk, action):
    from django.shortcuts import get_object_or_404

    testimonial = get_object_or_404(Testimonial, pk=pk)
    if action == "approve":
        testimonial.status = Testimonial.STATUS_APPROVED
    elif action == "hide":
        testimonial.status = Testimonial.STATUS_HIDDEN
    elif action == "feature":
        testimonial.is_featured = True
    elif action == "unfeature":
        testimonial.is_featured = False
    elif action == "delete":
        testimonial.delete()
        messages.success(request, "Testimonial deleted.")
        return redirect("testimonials:moderate_list")
    testimonial.save()
    messages.success(request, "Testimonial updated.")
    return redirect("testimonials:moderate_list")
