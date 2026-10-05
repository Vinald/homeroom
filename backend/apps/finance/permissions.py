from rest_framework.permissions import SAFE_METHODS, BasePermission


class FinancePermission(BasePermission):
    """
    Admins manage fee structures, invoices, and payments. Students get
    read-only access to their own invoices/payments. Parents get the same
    read-only shape, scoped to their own children's invoices/payments.
    """

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.role in (user.Role.STUDENT, user.Role.PARENT):
            return request.method in SAFE_METHODS
        return user.role == user.Role.SCHOOL_ADMIN
