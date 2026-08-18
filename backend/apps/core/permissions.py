from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsPlatformAdmin(BasePermission):
    """Platform-admin-only endpoints — cross-tenant management (schools, billing)."""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.role == user.Role.PLATFORM_ADMIN)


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


class SchoolStaffReadOnlyOrAdminWrite(BasePermission):
    """
    Admins (platform/school) can read and write. Teachers can read only.
    Students/parents get no access here — they're handled elsewhere.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return user.role in (user.Role.PLATFORM_ADMIN, user.Role.SCHOOL_ADMIN, user.Role.TEACHER)
        return user.role in (user.Role.PLATFORM_ADMIN, user.Role.SCHOOL_ADMIN)

    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role == user.Role.PLATFORM_ADMIN:
            return True
        return getattr(obj, "school_id", None) == user.school_id
