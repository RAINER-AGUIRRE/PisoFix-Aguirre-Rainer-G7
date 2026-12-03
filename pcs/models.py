from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models.functions import Lower
from django.urls import reverse


class PC(models.Model):
    """One computer in the shop. The core record that problems and maintenance attach to."""

    class Status(models.TextChoices):
        WORKING = "working", "Working"
        ATTENTION = "attention", "Needs attention"
        REPAIR = "repair", "Under repair"

    name = models.CharField("PC name", max_length=50, help_text="The label on the unit, for example PC-01.")
    processor = models.CharField(max_length=100, help_text="For example Intel Core i5-12400F.")
    ram_gb = models.PositiveSmallIntegerField(
        "RAM (GB)", validators=[MinValueValidator(1), MaxValueValidator(512)]
    )
    storage = models.CharField(max_length=100, help_text="For example 512 GB SSD.")
    gpu = models.CharField("Graphics card", max_length=100, blank=True)
    operating_system = models.CharField(max_length=100, blank=True)
    purchase_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.WORKING)
    notes = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="pcs",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "PC"
        constraints = [models.UniqueConstraint(Lower("name"), name="unique_pc_name_ci")]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("pcs:detail", args=[self.pk])

    @property
    def needs_warning(self):
        return self.status != self.Status.WORKING

    def can_be_edited_by(self, user):
        """Owners edit any PC. Technicians edit only the PCs they added."""
        return user.is_authenticated and (user.is_owner or self.created_by_id == user.id)

    def can_be_deleted_by(self, user):
        return user.is_authenticated and user.is_owner
