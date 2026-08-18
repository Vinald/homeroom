from rest_framework.permissions import SAFE_METHODS, BasePermission


class GradePermission(BasePermission):
    """
    Same shape as attendance: admins full access scoped to school; teachers
    read/write, but only for subjects they teach (checked in the view);
    students read-only, own grades only (checked in get_queryset).
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.role == user.Role.STUDENT:
            return request.method in SAFE_METHODS
        return user.role in (
            user.Role.PLATFORM_ADMIN,
            user.Role.SCHOOL_ADMIN,
            user.Role.TEACHER,
        )
