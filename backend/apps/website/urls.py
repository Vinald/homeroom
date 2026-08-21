from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import (
    AnnouncementViewSet,
    ContactMessageViewSet,
    HeroSlideViewSet,
    MediaItemViewSet,
    PageViewSet,
    PublicAnnouncementsView,
    PublicContactSubmitView,
    PublicHeroSlidesView,
    PublicMediaView,
    PublicPageDetailView,
    PublicPagesView,
    PublicSiteView,
    PublicStaffView,
    SiteSettingsView,
    StaffMemberViewSet,
)

router = SimpleRouter()
router.register("website/pages", PageViewSet, basename="website-page")
router.register("website/announcements", AnnouncementViewSet, basename="website-announcement")
router.register("website/media", MediaItemViewSet, basename="website-media")
router.register("website/hero-slides", HeroSlideViewSet, basename="website-hero-slide")
router.register("website/staff", StaffMemberViewSet, basename="website-staff")
router.register("website/contact-messages", ContactMessageViewSet, basename="website-contact-message")

urlpatterns = router.urls + [
    path("website/settings/", SiteSettingsView.as_view(), name="website-settings"),
    path("public/<slug:school_slug>/site/", PublicSiteView.as_view(), name="public-site"),
    path("public/<slug:school_slug>/pages/", PublicPagesView.as_view(), name="public-pages"),
    path("public/<slug:school_slug>/pages/<slug:slug>/", PublicPageDetailView.as_view(), name="public-page"),
    path(
        "public/<slug:school_slug>/announcements/",
        PublicAnnouncementsView.as_view(),
        name="public-announcements",
    ),
    path("public/<slug:school_slug>/media/", PublicMediaView.as_view(), name="public-media"),
    path(
        "public/<slug:school_slug>/hero-slides/",
        PublicHeroSlidesView.as_view(),
        name="public-hero-slides",
    ),
    path("public/<slug:school_slug>/staff/", PublicStaffView.as_view(), name="public-staff"),
    path("public/<slug:school_slug>/contact/", PublicContactSubmitView.as_view(), name="public-contact"),
]
