from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Enquiry(TimeStampedModel):
    STATUS_IN_QUEUE = "in_queue"
    STATUS_CONTACTED = "contacted"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_IN_QUEUE, "In Queue"),
        (STATUS_CONTACTED, "Contacted"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_CANCELLED, "Cancelled"),
    ]

    PROJECT_TYPE_CHOICES = [
        ("residential", "Residential"),
        ("commercial", "Commercial"),
        ("office", "Office"),
        ("kitchen", "Modular Kitchen"),
        ("renovation", "Renovation"),
        ("other", "Other"),
    ]

    BUDGET_CHOICES = [
        ("under_5l", "Under ₹5 Lakh"),
        ("5l_10l", "₹5–10 Lakh"),
        ("10l_25l", "₹10–25 Lakh"),
        ("25l_plus", "₹25 Lakh+"),
        ("not_sure", "Not sure yet"),
    ]

    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    project_type = models.CharField(max_length=20, choices=PROJECT_TYPE_CHOICES, blank=True)
    budget_range = models.CharField(max_length=20, choices=BUDGET_CHOICES, blank=True)
    location = models.CharField(max_length=150, blank=True)
    message = models.TextField()

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_IN_QUEUE, db_index=True)
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_enquiries"
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Enquiries"
        indexes = [models.Index(fields=["status"]), models.Index(fields=["-created_at"])]

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


class EnquiryNote(TimeStampedModel):
    """Internal-only notes — never exposed to the person who submitted the enquiry."""

    enquiry = models.ForeignKey(Enquiry, on_delete=models.CASCADE, related_name="notes")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    note = models.TextField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Note on {self.enquiry.name} by {self.author}"
