from rest_framework.permissions import BasePermission, SAFE_METHODS


class AttendancePermission(BasePermission):
    """
    Platform/school admins: full access, scoped to their school.
    Teachers: read/write, but only for sections they're assigned to (checked
    in the view's get_queryset/perform_create, not here).
    Students: read-only, and only their own records (checked in get_queryset).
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
