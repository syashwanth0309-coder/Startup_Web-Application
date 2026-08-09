from datetime import timedelta

from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.permissions import content_manager_required, enquiry_manager_required
from apps.analytics.models import PageView
from apps.blog.models import BlogPost
from apps.enquiries.models import Enquiry
from apps.media_manager.models import GalleryImage, GalleryVideo
from apps.projects.models import Project
from apps.testimonials.models import Testimonial


@enquiry_manager_required
def dashboard_home(request):
    thirty_days_ago = timezone.now() - timedelta(days=30)

    stats = {
        "Total Enquiries": Enquiry.objects.count(),
        "Pending Enquiries": Enquiry.objects.filter(status=Enquiry.STATUS_IN_QUEUE).count(),
        "Active Projects": Project.objects.filter(status=Project.STATUS_PUBLISHED).count(),
        "Published Blogs": BlogPost.objects.filter(status=BlogPost.STATUS_PUBLISHED).count(),
        "Images": GalleryImage.objects.count(),
        "Videos": GalleryVideo.objects.count(),
        "Testimonials": Testimonial.objects.filter(status=Testimonial.STATUS_APPROVED).count(),
        "Registered Users": User.objects.count(),
    }

    enquiries_over_time = (
        Enquiry.objects.filter(created_at__gte=thirty_days_ago)
        .extra(select={"day": "date(created_at)"})
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )

    most_viewed_pages = PageView.objects.values("path").annotate(views=Count("id")).order_by("-views")[:8]

    recent_enquiries = Enquiry.objects.select_related("assigned_to").order_by("-created_at")[:8]

    return render(
        request,
        "admin_panel/dashboard.html",
        {
            "stats": stats,
            "enquiries_over_time": list(enquiries_over_time),
            "most_viewed_pages": most_viewed_pages,
            "recent_enquiries": recent_enquiries,
        },
    )


@content_manager_required
def content_management(request):
    """Renders the central Content Management panel (spec §12)."""
    from apps.core.models import SectionToggle, SiteSettings
    from apps.core.forms import SectionToggleFormSet, SiteSettingsForm

    settings_obj = SiteSettings.objects.current()
    settings_form = SiteSettingsForm(instance=settings_obj)

    # Ensure a toggle row exists for every known section so the panel table
    # always renders a complete set of controls.
    for key, _ in SectionToggle.SECTION_CHOICES:
        SectionToggle.objects.get_or_create(section_key=key)
    toggle_formset = SectionToggleFormSet(queryset=SectionToggle.objects.all())

    if request.method == "POST":
        if "save_settings" in request.POST:
            settings_form = SiteSettingsForm(request.POST, request.FILES, instance=settings_obj)
            if settings_form.is_valid():
                settings_form.save()
                from django.contrib import messages

                messages.success(request, "Site settings updated.")
                from django.shortcuts import redirect

                return redirect("dashboard:content_management")
        elif "save_sections" in request.POST:
            toggle_formset = SectionToggleFormSet(request.POST, queryset=SectionToggle.objects.all())
            if toggle_formset.is_valid():
                toggle_formset.save()
                from django.contrib import messages

                messages.success(request, "Homepage sections updated.")
                from django.shortcuts import redirect

                return redirect("dashboard:content_management")

    return render(
        request,
        "admin_panel/content_management.html",
        {"settings_form": settings_form, "toggle_formset": toggle_formset},
    )
