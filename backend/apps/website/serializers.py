from rest_framework import serializers

from .models import (
    Announcement,
    ContactMessage,
    HeroSlide,
    MediaItem,
    Page,
    SiteSettings,
    StaffMember,
)


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = [
            "id",
            "name",
            "logo",
            "theme_primary_color",
            "theme_secondary_color",
            "tagline",
            "banner_image",
            "contact_email",
            "contact_phone",
            "address",
            "social_links",
        ]


class PageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Page
        fields = ["id", "slug", "title", "content", "is_published", "order"]


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ["id", "title", "body", "published_at", "is_published"]


class MediaItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaItem
        fields = ["id", "image", "caption", "gallery_category", "is_published"]


class HeroSlideSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroSlide
        fields = ["id", "image", "title", "description", "order", "is_published"]


class StaffMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaffMember
        fields = ["id", "name", "title", "photo", "order", "is_published"]


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["id", "name", "email", "subject", "message", "submitted_at"]
        read_only_fields = fields


class ContactSubmitSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    subject = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")
    message = serializers.CharField()
