from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import (
    AnnouncementViewSet,
    MediaItemViewSet,
    PageViewSet,
    PublicAnnouncementsView,
    PublicMediaView,
    PublicPageDetailView,
    PublicPagesView,
    PublicSiteView,
    SiteSettingsView,
)

router = SimpleRouter()
router.register("website/pages", PageViewSet, basename="website-page")
router.register("website/announcements", AnnouncementViewSet, basename="website-announcement")
router.register("website/media", MediaItemViewSet, basename="website-media")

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
]
