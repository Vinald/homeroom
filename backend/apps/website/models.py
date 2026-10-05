from django.db import models

from apps.core.models import AuditModel


class SiteSettings(AuditModel):
    """
    Singleton — there is exactly one school, so exactly one row. Use
    `SiteSettings.get_solo()` rather than querying directly.
    """

    name = models.CharField(max_length=255, blank=True)
    logo = models.ImageField(upload_to="school_logos/", blank=True, null=True)
    theme_primary_color = models.CharField(max_length=7, blank=True, default="")
    theme_secondary_color = models.CharField(max_length=7, blank=True, default="")
    tagline = models.CharField(max_length=255, blank=True)
    banner_image = models.ImageField(upload_to="website_banners/", blank=True, null=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=32, blank=True)
    address = models.CharField(max_length=255, blank=True)
    social_links = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name_plural = "site settings"

    def __str__(self):
        return f"Site settings for {self.name or 'the school'}"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Page(AuditModel):
    slug = models.SlugField(max_length=64, unique=True)
    title = models.CharField(max_length=128)
    content = models.TextField(blank=True)
    is_published = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class Announcement(AuditModel):
    title = models.CharField(max_length=200)
    body = models.TextField(blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title


class MediaItem(AuditModel):
    image = models.ImageField(upload_to="website_media/")
    caption = models.CharField(max_length=255, blank=True)
    gallery_category = models.CharField(max_length=64, blank=True)
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.caption or f"Media #{self.pk}"


class HeroSlide(AuditModel):
    image = models.ImageField(upload_to="website_hero/")
    title = models.CharField(max_length=200, blank=True)
    description = models.CharField(max_length=500, blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title or f"Hero slide #{self.pk}"


class StaffMember(AuditModel):
    name = models.CharField(max_length=150)
    title = models.CharField(max_length=150, blank=True)
    photo = models.ImageField(upload_to="website_staff/", blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class ContactMessage(AuditModel):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.name} <{self.email}>"
