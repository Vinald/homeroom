from rest_framework.permissions import SAFE_METHODS, BasePermission


class FinancePermission(BasePermission):
    """
    Admins (platform/school) manage fee structures, invoices, and payments.
    Students get read-only access to their own invoices/payments — resolves
    the "student fee visibility" open decision from PLANNING.md: yes, same
    read-only pattern as attendance/grades (parent portal doesn't exist yet
    to be the only visibility channel).
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.role == user.Role.STUDENT:
            return request.method in SAFE_METHODS
        return user.role in (user.Role.PLATFORM_ADMIN, user.Role.SCHOOL_ADMIN)
