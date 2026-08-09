from django.test import Client, TestCase
from django.urls import reverse

from apps.accounts.models import Role, User
from apps.blog.models import BlogCategory, BlogPost
from apps.media_manager.models import GalleryImage
from apps.projects.models import Project, ProjectCategory
from apps.testimonials.models import Testimonial


class ContentVisibilityTests(TestCase):
    """Draft/hidden content must never leak into public pages (spec §12/§33)."""

    def setUp(self):
        cat = ProjectCategory.objects.create(name="Residential", slug="residential")
        self.published = Project.objects.create(
            title="Published Project", slug="published-project", description="x", category=cat,
            status=Project.STATUS_PUBLISHED,
        )
        self.draft = Project.objects.create(
            title="Draft Project", slug="draft-project", description="x", category=cat,
            status=Project.STATUS_DRAFT,
        )

    def test_only_published_projects_appear_in_list(self):
        response = self.client.get(reverse("projects:list"))
        self.assertContains(response, "Published Project")
        self.assertNotContains(response, "Draft Project")

    def test_draft_project_detail_is_404(self):
        response = self.client.get(reverse("projects:detail", args=["draft-project"]))
        self.assertEqual(response.status_code, 404)


class TestimonialModerationTests(TestCase):
    def test_pending_testimonial_not_shown_on_homepage(self):
        Testimonial.objects.create(name="Pending Person", rating=5, comment="Great work", status=Testimonial.STATUS_PENDING)
        response = self.client.get(reverse("core:home"))
        self.assertNotContains(response, "Pending Person")

    def test_approved_featured_testimonial_shown_on_homepage(self):
        Testimonial.objects.create(
            name="Happy Client", rating=5, comment="Wonderful experience overall",
            status=Testimonial.STATUS_APPROVED, is_featured=True,
        )
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "Happy Client")


class SecurityTests(TestCase):
    def test_csrf_protection_enabled_on_contact_form(self):
        csrf_client = Client(enforce_csrf_checks=True)
        response = csrf_client.post(reverse("enquiries:create"), {
            "name": "X", "email": "x@example.com", "phone": "9876543210",
            "message": "This message is definitely long enough.", "website": "",
        })
        self.assertEqual(response.status_code, 403)

    def test_django_admin_requires_staff(self):
        User.objects.create_user(username="normal", password="x", role=Role.CUSTOMER)
        self.client.login(username="normal", password="x")
        response = self.client.get("/django-admin/")
        self.assertNotEqual(response.status_code, 200)

    def test_error_pages_do_not_leak_debug_info(self):
        response = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertNotContains(response, "Traceback", status_code=404)
