from rest_framework import viewsets

from .permissions import IsSchoolAdminOrPlatformAdmin


class TenantScopedModelViewSet(viewsets.ModelViewSet):
    """
    Base for any viewset over a TenantScopedModel. A school admin only ever
    sees/creates rows for their own school; the platform admin sees
    everything and must pass ?school=<id> to filter or to create.
    """

    permission_classes = [IsSchoolAdminOrPlatformAdmin]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == user.Role.PLATFORM_ADMIN:
            school_id = self.request.query_params.get("school")
            return qs.filter(school_id=school_id) if school_id else qs
        return qs.filter(school_id=user.school_id)

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == user.Role.PLATFORM_ADMIN:
            serializer.save()
        else:
            serializer.save(school_id=user.school_id)
