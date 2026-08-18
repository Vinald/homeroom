from django.db import models

from apps.core.models import TenantScopedModel


class SiteSettings(TenantScopedModel):
    """One per school — created on first access if it doesn't exist yet."""

    tagline = models.CharField(max_length=255, blank=True)
    banner_image = models.ImageField(upload_to="website_banners/", blank=True, null=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=32, blank=True)
    address = models.CharField(max_length=255, blank=True)
    social_links = models.JSONField(default=dict, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["school"], name="unique_site_settings_per_school")
        ]
        verbose_name_plural = "site settings"

    def __str__(self):
        return f"Site settings for {self.school.name}"


class Page(TenantScopedModel):
    slug = models.SlugField(max_length=64)
    title = models.CharField(max_length=128)
    content = models.TextField(blank=True)
    is_published = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["school", "slug"], name="unique_page_slug_per_school")
        ]
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.title} ({self.school.name})"


class Announcement(TenantScopedModel):
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title


class MediaItem(TenantScopedModel):
    image = models.ImageField(upload_to="website_media/")
    caption = models.CharField(max_length=255, blank=True)
    gallery_category = models.CharField(max_length=64, blank=True)

    def __str__(self):
        return self.caption or f"Media #{self.pk}"
