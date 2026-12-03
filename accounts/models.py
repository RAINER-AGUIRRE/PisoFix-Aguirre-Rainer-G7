from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse

phone_validator = RegexValidator(
    regex=r"^\+?[0-9][0-9\s\-]{6,14}$",
    message="Enter a valid contact number, for example 0917 123 4567.",
)


class User(AbstractUser):
    """PisoFix user. Django hashes the password; the role decides the dashboard."""

    class Role(models.TextChoices):
        OWNER = "owner", "Shop Owner"
        TECHNICIAN = "technician", "Technician"

    email = models.EmailField("email address", unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.TECHNICIAN)
    contact_number = models.CharField(max_length=20, blank=True, validators=[phone_validator])
    profile_photo = models.ImageField(upload_to="profile_photos/", blank=True)

    def save(self, *args, **kwargs):
        # Accounts made with `createsuperuser` should land on the owner dashboard.
        if self.is_superuser:
            self.role = self.Role.OWNER
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

    @property
    def is_owner(self):
        return self.role == self.Role.OWNER

    @property
    def is_technician(self):
        return self.role == self.Role.TECHNICIAN

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def initials(self):
        parts = [p for p in (self.first_name, self.last_name) if p]
        letters = "".join(p[0] for p in parts) if parts else self.username[:2]
        return letters.upper()

    def get_dashboard_url(self):
        return reverse("accounts:owner_dashboard" if self.is_owner else "accounts:technician_dashboard")
