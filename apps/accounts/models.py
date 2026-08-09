from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.TextChoices):
    """
    Quick-reference role label for UI branching only (which panel nav items
    to render). Actual permission enforcement always goes through Django
    Groups/Permissions — see accounts.permissions and each view's
    @permission_required — never through this field alone.
    """

    SUPER_ADMIN = "super_admin", "Super Admin"
    CONTENT_MANAGER = "content_manager", "Content Manager"
    ENQUIRY_MANAGER = "enquiry_manager", "Enquiry Manager"
    CUSTOMER = "customer", "Customer"


class User(AbstractUser):
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER)
    phone_number = models.CharField(max_length=20, blank=True)

    class Meta:
        indexes = [models.Index(fields=["role"])]

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_super_admin(self):
        return self.role == Role.SUPER_ADMIN or self.is_superuser

    @property
    def is_content_manager(self):
        return self.role in (Role.SUPER_ADMIN, Role.CONTENT_MANAGER) or self.is_superuser

    @property
    def is_enquiry_manager(self):
        return self.role in (Role.SUPER_ADMIN, Role.ENQUIRY_MANAGER) or self.is_superuser
