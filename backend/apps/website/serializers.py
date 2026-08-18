from rest_framework import serializers

from .models import Announcement, MediaItem, Page, SiteSettings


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
        fields = ["id", "school", "image", "caption", "gallery_category"]
        read_only_fields = ["school"]
