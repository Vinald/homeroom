from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.permissions import IsPlatformAdmin

from .models import School
from .serializers import SchoolSerializer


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
