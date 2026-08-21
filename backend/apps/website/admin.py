from django.contrib import admin

from .models import Announcement, ContactMessage, HeroSlide, MediaItem, Page, SiteSettings, StaffMember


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
    list_display = ("caption", "gallery_category", "school", "is_published")
    list_filter = ("gallery_category", "is_published", "school")


@admin.register(HeroSlide)
class HeroSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "school", "order", "is_published")
    list_filter = ("is_published", "school")


@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "title", "school", "order", "is_published")
    list_filter = ("is_published", "school")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "school", "submitted_at")
    list_filter = ("school",)
