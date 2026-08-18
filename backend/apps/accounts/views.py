from rest_framework import generics, permissions, status
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import CurrentUserSerializer


class LoginView(TokenObtainPairView):
    """POST /api/v1/auth/login/ — returns {access, refresh} on valid email/password."""


class LogoutView(APIView):
    """POST /api/v1/auth/logout/ — blacklists the given refresh token."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        refresh = request.data.get("refresh")
        if not refresh:
            raise ValidationError({"refresh": "This field is required."})
        try:
            RefreshToken(refresh).blacklist()
        except Exception as exc:
            raise ValidationError({"refresh": "Invalid or already-blacklisted token."}) from exc
        return Response(status=status.HTTP_205_RESET_CONTENT)


class CurrentUserView(generics.RetrieveAPIView):
    """GET /api/v1/auth/me/ — the authenticated user's own profile."""

    serializer_class = CurrentUserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
