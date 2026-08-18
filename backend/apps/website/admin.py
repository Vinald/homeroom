from django.contrib import admin

from .models import Announcement, MediaItem, Page, SiteSettings


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ("school", "tagline", "contact_email")


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "school", "is_published", "order")
    list_filter = ("is_published", "school")


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "school", "is_published", "published_at")
    list_filter = ("is_published", "school")


@admin.register(MediaItem)
class MediaItemAdmin(admin.ModelAdmin):
    list_display = ("caption", "gallery_category", "school")
    list_filter = ("gallery_category", "school")
