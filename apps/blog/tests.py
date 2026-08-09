import io

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from apps.accounts.models import Role, User
from .models import BlogPost


def make_test_image():
    buf = io.BytesIO()
    Image.new("RGB", (100, 100), "red").save(buf, format="JPEG")
    buf.seek(0)
    return SimpleUploadedFile("test.jpg", buf.read(), content_type="image/jpeg")


class BlogContentTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username="writer", password="x", role=Role.CONTENT_MANAGER)

    def test_create_and_publish_blog_post(self):
        post = BlogPost.objects.create(
            title="Test Post", slug="test-post", content="<p>hello</p>", author=self.author,
            status=BlogPost.STATUS_PUBLISHED, featured_image=make_test_image(),
        )
        response = self.client.get(reverse("blog:detail", args=["test-post"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Post")

    def test_draft_post_not_publicly_visible(self):
        BlogPost.objects.create(
            title="Draft Post", slug="draft-post", content="<p>hidden</p>", author=self.author,
            status=BlogPost.STATUS_DRAFT, featured_image=make_test_image(),
        )
        response = self.client.get(reverse("blog:detail", args=["draft-post"]))
        self.assertEqual(response.status_code, 404)

    def test_blog_search_filters_by_title(self):
        BlogPost.objects.create(
            title="Kitchen Ideas", slug="kitchen-ideas", content="x", author=self.author,
            status=BlogPost.STATUS_PUBLISHED, featured_image=make_test_image(),
        )
        BlogPost.objects.create(
            title="Bedroom Ideas", slug="bedroom-ideas", content="x", author=self.author,
            status=BlogPost.STATUS_PUBLISHED, featured_image=make_test_image(),
        )
        response = self.client.get(reverse("blog:list"), {"q": "Kitchen"})
        self.assertContains(response, "Kitchen Ideas")
        self.assertNotContains(response, "Bedroom Ideas")
