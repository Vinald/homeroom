from rest_framework.permissions import BasePermission


class IsSchoolAdminOrPlatformAdmin(BasePermission):
    """
    Only school admins (scoped to their own school) and the platform admin
    (unscoped) may use these endpoints. Teachers/students/parents are
    handled by their own, narrower permission classes elsewhere.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return user.role in (user.Role.SCHOOL_ADMIN, user.Role.PLATFORM_ADMIN)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role == user.Role.PLATFORM_ADMIN:
            return True
        return getattr(obj, "school_id", None) == user.school_id
