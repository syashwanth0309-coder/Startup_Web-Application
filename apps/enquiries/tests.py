from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import Role, User
from .models import Enquiry


VALID_PAYLOAD = {
    "name": "Test User", "email": "test@example.com", "phone": "9876543210",
    "project_type": "residential", "budget_range": "5l_10l", "location": "Chennai",
    "message": "Looking to redesign my 2BHK apartment living room and kitchen.",
    "website": "",
}


class EnquiryFormTests(TestCase):
    def test_valid_submission_creates_enquiry_in_queue(self):
        response = self.client.post(reverse("enquiries:create"), VALID_PAYLOAD)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Enquiry.objects.count(), 1)
        self.assertEqual(Enquiry.objects.first().status, Enquiry.STATUS_IN_QUEUE)

    def test_honeypot_field_rejects_bots(self):
        payload = {**VALID_PAYLOAD, "website": "http://spam.example.com"}
        self.client.post(reverse("enquiries:create"), payload)
        self.assertEqual(Enquiry.objects.count(), 0)

    def test_short_message_rejected(self):
        payload = {**VALID_PAYLOAD, "message": "too short"}
        response = self.client.post(reverse("enquiries:create"), payload)
        self.assertEqual(Enquiry.objects.count(), 0)
        self.assertContains(response, "detail")

    def test_invalid_phone_rejected(self):
        payload = {**VALID_PAYLOAD, "phone": "123"}
        self.client.post(reverse("enquiries:create"), payload)
        self.assertEqual(Enquiry.objects.count(), 0)


class EnquiryStatusAndAuthorizationTests(TestCase):
    def setUp(self):
        self.enquiry = Enquiry.objects.create(
            name="Jane", email="jane@example.com", phone="9876543210", message="A detailed enquiry message here."
        )
        self.manager = User.objects.create_user(username="mgr", password="x", role=Role.ENQUIRY_MANAGER)
        self.customer = User.objects.create_user(username="cust", password="x", role=Role.CUSTOMER)

    def test_manager_can_change_status(self):
        self.client.force_login(self.manager)
        response = self.client.post(
            reverse("enquiries:detail", args=[self.enquiry.pk]),
            {"update_status": "1", "status": Enquiry.STATUS_CONTACTED, "assigned_to": ""},
        )
        self.assertEqual(response.status_code, 302)
        self.enquiry.refresh_from_db()
        self.assertEqual(self.enquiry.status, Enquiry.STATUS_CONTACTED)

    def test_customer_cannot_view_enquiry_detail(self):
        self.client.force_login(self.customer)
        response = self.client.get(reverse("enquiries:detail", args=[self.enquiry.pk]))
        self.assertEqual(response.status_code, 302)

    def test_export_requires_enquiry_manager_role(self):
        self.client.force_login(self.customer)
        response = self.client.get(reverse("enquiries:export"))
        self.assertEqual(response.status_code, 302)

        self.client.force_login(self.manager)
        response = self.client.get(reverse("enquiries:export"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
