from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsSchoolAdmin(BasePermission):
    """
    Only school admins may use these endpoints. Teachers/students/parents
    are handled by their own, narrower permission classes elsewhere.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return user.role == user.Role.SCHOOL_ADMIN

    def has_object_permission(self, request, view, obj):
        return True


class SchoolStaffReadOnlyOrAdminWrite(BasePermission):
    """
    Admins can read and write. Teachers can read only.
    Students/parents get no access here — they're handled elsewhere.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return user.role in (user.Role.SCHOOL_ADMIN, user.Role.TEACHER)
        return user.role == user.Role.SCHOOL_ADMIN

    def has_object_permission(self, request, view, obj):
        return True
