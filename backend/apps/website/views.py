from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet

from apps.core.notifications import notify_contact_message
from apps.core.permissions import IsSchoolAdmin

from .models import Announcement, ContactMessage, HeroSlide, MediaItem, Page, SiteSettings, StaffMember
from .serializers import (
    AnnouncementSerializer,
    ContactMessageSerializer,
    ContactSubmitSerializer,
    HeroSlideSerializer,
    MediaItemSerializer,
    PageSerializer,
    SiteSettingsSerializer,
    StaffMemberSerializer,
)


class SiteSettingsView(APIView):
    """GET/PATCH /website/settings/: the single site-settings row for this school."""

    permission_classes = [IsSchoolAdmin]

    def get(self, request):
        settings_obj = SiteSettings.get_solo()
        return Response(SiteSettingsSerializer(settings_obj, context={"request": request}).data)

    def patch(self, request):
        settings_obj = SiteSettings.get_solo()
        serializer = SiteSettingsSerializer(
            settings_obj, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PageViewSet(ModelViewSet):
    queryset = Page.objects.all()
    serializer_class = PageSerializer
    permission_classes = [IsSchoolAdmin]


class AnnouncementViewSet(ModelViewSet):
    queryset = Announcement.objects.all()
    serializer_class = AnnouncementSerializer
    permission_classes = [IsSchoolAdmin]


class MediaItemViewSet(ModelViewSet):
    queryset = MediaItem.objects.all()
    serializer_class = MediaItemSerializer
    permission_classes = [IsSchoolAdmin]


class HeroSlideViewSet(ModelViewSet):
    queryset = HeroSlide.objects.all()
    serializer_class = HeroSlideSerializer
    permission_classes = [IsSchoolAdmin]


class StaffMemberViewSet(ModelViewSet):
    queryset = StaffMember.objects.all()
    serializer_class = StaffMemberSerializer
    permission_classes = [IsSchoolAdmin]


class ContactMessageViewSet(ModelViewSet):
    """Read-only admin inbox: messages only ever arrive via PublicContactSubmitView."""

    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [IsSchoolAdmin]
    http_method_names = ["get", "delete", "head", "options"]


# --- Public, unauthenticated; there's exactly one school/site now ---


class PublicSiteView(APIView):
    """GET /public/site/: school identity + site settings, no auth."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        settings_obj = SiteSettings.get_solo()
        logo_url = request.build_absolute_uri(settings_obj.logo.url) if settings_obj.logo else None
        return Response(
            {
                "name": settings_obj.name,
                "logo": logo_url,
                "theme_primary_color": settings_obj.theme_primary_color,
                "theme_secondary_color": settings_obj.theme_secondary_color,
                "tagline": settings_obj.tagline,
                "banner_image": (
                    request.build_absolute_uri(settings_obj.banner_image.url)
                    if settings_obj.banner_image
                    else None
                ),
                "contact_email": settings_obj.contact_email,
                "contact_phone": settings_obj.contact_phone,
                "address": settings_obj.address,
                "social_links": settings_obj.social_links,
            }
        )


class PublicPagesView(APIView):
    """GET /public/pages/: published pages, for building nav."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        pages = Page.objects.filter(is_published=True)
        return Response(PageSerializer(pages, many=True, context={"request": request}).data)


class PublicPageDetailView(APIView):
    """GET /public/pages/{slug}/: one published page's content."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, slug):
        from django.shortcuts import get_object_or_404

        page = get_object_or_404(Page, slug=slug, is_published=True)
        return Response(PageSerializer(page, context={"request": request}).data)


class PublicAnnouncementsView(APIView):
    """GET /public/announcements/: published announcements, newest first."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        announcements = Announcement.objects.filter(is_published=True)
        return Response(AnnouncementSerializer(announcements, many=True, context={"request": request}).data)


class PublicMediaView(APIView):
    """GET /public/media/: the school's published photo gallery."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        media = MediaItem.objects.filter(is_published=True)
        return Response(MediaItemSerializer(media, many=True, context={"request": request}).data)


class PublicHeroSlidesView(APIView):
    """GET /public/hero-slides/: published hero slides, in order."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        slides = HeroSlide.objects.filter(is_published=True)
        return Response(HeroSlideSerializer(slides, many=True, context={"request": request}).data)


class PublicStaffView(APIView):
    """GET /public/staff/: published staff directory, in order."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        staff = StaffMember.objects.filter(is_published=True)
        return Response(StaffMemberSerializer(staff, many=True, context={"request": request}).data)


class PublicContactSubmitView(APIView):
    """
    POST /public/contact/: a website visitor's contact form submission.
    Saved (so the school has a real inbox, not just an email that might
    get lost) and emailed to the school's contact address, best-effort:
    a mail failure never turns into a failed submission.
    """

    permission_classes = [permissions.AllowAny]
    # Per-IP limit so an unauthenticated form can't be used to flood the
    # school's inbox.
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "contact"

    def post(self, request):
        serializer = ContactSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = ContactMessage.objects.create(**serializer.validated_data)
        notify_contact_message(message)
        return Response(status=status.HTTP_204_NO_CONTENT)
