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
            "school",
            "tagline",
            "banner_image",
            "contact_email",
            "contact_phone",
            "address",
            "social_links",
        ]
        read_only_fields = ["school"]


class PageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Page
        fields = ["id", "school", "slug", "title", "content", "is_published", "order"]
        read_only_fields = ["school"]


class AnnouncementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Announcement
        fields = ["id", "school", "title", "body", "published_at", "is_published"]
        read_only_fields = ["school"]


class MediaItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaItem
        fields = ["id", "school", "image", "caption", "gallery_category", "is_published"]
        read_only_fields = ["school"]


class HeroSlideSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeroSlide
        fields = ["id", "school", "image", "title", "description", "order", "is_published"]
        read_only_fields = ["school"]


class StaffMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = StaffMember
        fields = ["id", "school", "name", "title", "photo", "order", "is_published"]
        read_only_fields = ["school"]


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["id", "school", "name", "email", "subject", "message", "submitted_at"]
        read_only_fields = fields


class ContactSubmitSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    subject = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")
    message = serializers.CharField()
