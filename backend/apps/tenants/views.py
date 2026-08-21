from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import IsPlatformAdmin, IsSchoolAdminOrPlatformAdmin

from .models import School
from .serializers import MySchoolSerializer, SchoolSerializer


class SchoolViewSet(viewsets.ModelViewSet):
    """
    Platform-admin-only. Schools themselves are normally created via the
    self-serve /signup/ flow (see `apps.billing`) — this covers listing,
    inspecting, and suspending/activating tenants after the fact.
    """

    queryset = School.objects.select_related("subscription", "subscription__plan").all()
    serializer_class = SchoolSerializer
    permission_classes = [IsPlatformAdmin]

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):
        school = self.get_object()
        school.is_active = False
        school.save(update_fields=["is_active"])
        return Response(self.get_serializer(school).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        school = self.get_object()
        school.is_active = True
        school.save(update_fields=["is_active"])
        return Response(self.get_serializer(school).data)


class MySchoolView(APIView):
    """
    GET/PATCH /schools/me/ — self-service branding (logo, theme colors) for
    the school admin's own school; platform admin must pass ?school=<id>.
    Deliberately separate from SchoolViewSet, which stays platform-admin-only.
    """

    permission_classes = [IsSchoolAdminOrPlatformAdmin]

    def _resolve_school(self, request):
        user = request.user
        if user.role == user.Role.PLATFORM_ADMIN:
            school_id = request.query_params.get("school") or request.data.get("school")
            if not school_id:
                raise ValidationError({"school": "Required for the platform admin."})
            return get_object_or_404(School, pk=school_id)
        return user.school

    def get(self, request):
        return Response(MySchoolSerializer(self._resolve_school(request), context={"request": request}).data)

    def patch(self, request):
        school = self._resolve_school(request)
        serializer = MySchoolSerializer(school, data=request.data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
