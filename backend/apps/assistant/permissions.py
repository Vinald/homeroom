from rest_framework.permissions import BasePermission


class AssistantPermission(BasePermission):
    """Only school admins (own school) and the platform admin may query the AI assistant."""

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return user.role in (user.Role.SCHOOL_ADMIN, user.Role.PLATFORM_ADMIN)
