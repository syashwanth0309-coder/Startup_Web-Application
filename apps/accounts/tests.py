from django.test import TestCase
from django.urls import reverse

from .models import Role, User


class AuthenticationTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(reverse("accounts:signup"), {
            "username": "newuser", "first_name": "New", "last_name": "User",
            "email": "new@example.com", "password1": "SuperSecret123!", "password2": "SuperSecret123!",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_signup_rejects_duplicate_email(self):
        User.objects.create_user(username="existing", email="dup@example.com", password="x")
        response = self.client.post(reverse("accounts:signup"), {
            "username": "another", "first_name": "A", "last_name": "B",
            "email": "dup@example.com", "password1": "SuperSecret123!", "password2": "SuperSecret123!",
        })
        self.assertEqual(response.status_code, 200)  # re-rendered with errors
        self.assertFalse(User.objects.filter(username="another").exists())

    def test_login_and_logout(self):
        User.objects.create_user(username="bob", password="SuperSecret123!")
        login_ok = self.client.login(username="bob", password="SuperSecret123!")
        self.assertTrue(login_ok)
        response = self.client.post(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 302)

    def test_passwords_are_hashed_not_plaintext(self):
        user = User.objects.create_user(username="carol", password="SuperSecret123!")
        self.assertNotEqual(user.password, "SuperSecret123!")
        self.assertTrue(user.password.startswith("pbkdf2_") or user.password.startswith("argon2"))


class RoleBasedAccessTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(username="cust", password="x", role=Role.CUSTOMER)
        self.enquiry_manager = User.objects.create_user(username="mgr", password="x", role=Role.ENQUIRY_MANAGER)
        self.content_manager = User.objects.create_user(username="cm", password="x", role=Role.CONTENT_MANAGER)

    def test_customer_cannot_access_panel(self):
        self.client.force_login(self.customer)
        response = self.client.get("/panel/enquiries/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_enquiry_manager_can_access_enquiries_but_not_content(self):
        self.client.force_login(self.enquiry_manager)
        self.assertEqual(self.client.get("/panel/enquiries/").status_code, 200)
        self.assertEqual(self.client.get("/panel/content/").status_code, 302)

    def test_content_manager_can_access_content_but_not_enquiries(self):
        self.client.force_login(self.content_manager)
        self.assertEqual(self.client.get("/panel/content/").status_code, 200)
        self.assertEqual(self.client.get("/panel/enquiries/").status_code, 302)

    def test_anonymous_user_redirected_from_panel(self):
        response = self.client.get("/panel/")
        self.assertEqual(response.status_code, 302)
