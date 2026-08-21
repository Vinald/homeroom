from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.notifications import notify_contact_message
from apps.core.permissions import IsSchoolAdminOrPlatformAdmin
from apps.core.viewsets import TenantScopedModelViewSet
from apps.tenants.models import School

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


def _resolve_school(request):
    user = request.user
    if user.role == user.Role.PLATFORM_ADMIN:
        school_id = request.query_params.get("school") or request.data.get("school")
        if not school_id:
            raise ValidationError({"school": "Required for the platform admin."})
        return get_object_or_404(School, pk=school_id)
    return user.school


class SiteSettingsView(APIView):
    """GET/PATCH /website/settings/ — one row per school, created on first access."""

    permission_classes = [IsSchoolAdminOrPlatformAdmin]

    def get(self, request):
        school = _resolve_school(request)
        settings_obj, _ = SiteSettings.objects.get_or_create(school=school)
        return Response(SiteSettingsSerializer(settings_obj, context={"request": request}).data)

    def patch(self, request):
        school = _resolve_school(request)
        settings_obj, _ = SiteSettings.objects.get_or_create(school=school)
        serializer = SiteSettingsSerializer(
            settings_obj, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PageViewSet(TenantScopedModelViewSet):
    queryset = Page.objects.all()
    serializer_class = PageSerializer
    permission_classes = [IsSchoolAdminOrPlatformAdmin]


class AnnouncementViewSet(TenantScopedModelViewSet):
    queryset = Announcement.objects.all()
    serializer_class = AnnouncementSerializer
    permission_classes = [IsSchoolAdminOrPlatformAdmin]


class MediaItemViewSet(TenantScopedModelViewSet):
    queryset = MediaItem.objects.all()
    serializer_class = MediaItemSerializer
    permission_classes = [IsSchoolAdminOrPlatformAdmin]


class HeroSlideViewSet(TenantScopedModelViewSet):
    queryset = HeroSlide.objects.all()
    serializer_class = HeroSlideSerializer
    permission_classes = [IsSchoolAdminOrPlatformAdmin]


class StaffMemberViewSet(TenantScopedModelViewSet):
    queryset = StaffMember.objects.all()
    serializer_class = StaffMemberSerializer
    permission_classes = [IsSchoolAdminOrPlatformAdmin]


class ContactMessageViewSet(TenantScopedModelViewSet):
    """Read-only admin inbox — messages only ever arrive via PublicContactSubmitView."""

    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [IsSchoolAdminOrPlatformAdmin]
    http_method_names = ["get", "delete", "head", "options"]


# --- Public, unauthenticated, resolved by subdomain ---


def _get_public_school(school_slug):
    return get_object_or_404(School, subdomain=school_slug, is_active=True)


class PublicSiteView(APIView):
    """GET /public/{school_slug}/site/ — school identity + site settings, no auth."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, school_slug):
        school = _get_public_school(school_slug)
        settings_obj = SiteSettings.objects.filter(school=school).first()
        logo_url = request.build_absolute_uri(school.logo.url) if school.logo else None
        return Response(
            {
                "name": school.name,
                "subdomain": school.subdomain,
                "logo": logo_url,
                "theme_primary_color": school.theme_primary_color,
                "theme_secondary_color": school.theme_secondary_color,
                "tagline": settings_obj.tagline if settings_obj else "",
                "banner_image": (
                    request.build_absolute_uri(settings_obj.banner_image.url)
                    if settings_obj and settings_obj.banner_image
                    else None
                ),
                "contact_email": settings_obj.contact_email if settings_obj else "",
                "contact_phone": settings_obj.contact_phone if settings_obj else "",
                "address": settings_obj.address if settings_obj else "",
                "social_links": settings_obj.social_links if settings_obj else {},
            }
        )


class PublicPagesView(APIView):
    """GET /public/{school_slug}/pages/ — published pages, for building nav."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, school_slug):
        school = _get_public_school(school_slug)
        pages = Page.objects.filter(school=school, is_published=True)
        return Response(PageSerializer(pages, many=True, context={"request": request}).data)


class PublicPageDetailView(APIView):
    """GET /public/{school_slug}/pages/{slug}/ — one published page's content."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, school_slug, slug):
        school = _get_public_school(school_slug)
        page = get_object_or_404(Page, school=school, slug=slug, is_published=True)
        return Response(PageSerializer(page, context={"request": request}).data)


class PublicAnnouncementsView(APIView):
    """GET /public/{school_slug}/announcements/ — published announcements, newest first."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, school_slug):
        school = _get_public_school(school_slug)
        announcements = Announcement.objects.filter(school=school, is_published=True)
        return Response(AnnouncementSerializer(announcements, many=True, context={"request": request}).data)


class PublicMediaView(APIView):
    """GET /public/{school_slug}/media/ — the school's published photo gallery."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, school_slug):
        school = _get_public_school(school_slug)
        media = MediaItem.objects.filter(school=school, is_published=True)
        return Response(MediaItemSerializer(media, many=True, context={"request": request}).data)


class PublicHeroSlidesView(APIView):
    """GET /public/{school_slug}/hero-slides/ — published hero slides, in order."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, school_slug):
        school = _get_public_school(school_slug)
        slides = HeroSlide.objects.filter(school=school, is_published=True)
        return Response(HeroSlideSerializer(slides, many=True, context={"request": request}).data)


class PublicStaffView(APIView):
    """GET /public/{school_slug}/staff/ — published staff directory, in order."""

    permission_classes = [permissions.AllowAny]

    def get(self, request, school_slug):
        school = _get_public_school(school_slug)
        staff = StaffMember.objects.filter(school=school, is_published=True)
        return Response(StaffMemberSerializer(staff, many=True, context={"request": request}).data)


class PublicContactSubmitView(APIView):
    """
    POST /public/{school_slug}/contact/ — a website visitor's contact form
    submission. Saved (so the school has a real inbox, not just an email
    that might get lost) and emailed to the school's contact address,
    best-effort — a mail failure never turns into a failed submission.
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request, school_slug):
        school = _get_public_school(school_slug)
        serializer = ContactSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = ContactMessage.objects.create(school=school, **serializer.validated_data)
        notify_contact_message(message)
        return Response(status=status.HTTP_204_NO_CONTENT)
