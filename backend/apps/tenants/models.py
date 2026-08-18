from django.db import models

from apps.core.models import AuditModel


class School(AuditModel):
    """A tenant. Every school-scoped model (via TenantScopedModel) belongs to one of these."""

    name = models.CharField(max_length=255)
    subdomain = models.SlugField(max_length=63, unique=True)
    custom_domain = models.CharField(max_length=255, blank=True, null=True)
    logo = models.ImageField(upload_to="school_logos/", blank=True, null=True)
    theme_primary_color = models.CharField(max_length=7, blank=True, default="")
    theme_secondary_color = models.CharField(max_length=7, blank=True, default="")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name
