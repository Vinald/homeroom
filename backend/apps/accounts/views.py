import csv
import io

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.db import IntegrityError, transaction
from rest_framework import generics, permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import RefreshToken

from apps.core.notifications import notify_password_reset
from apps.core.permissions import IsSchoolAdmin
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import ParentProfile, StudentProfile, TeacherProfile, User
from .serializers import (
    CurrentUserSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    StudentSerializer,
    TeacherSerializer,
)


class LoginView(TokenObtainPairView):
    """POST /api/v1/auth/login/: returns {access, refresh} on valid email/password."""

    # Per-IP limit on login attempts, against password guessing.
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


class PasswordResetRequestView(APIView):
    """
    POST /api/v1/auth/password-reset/ {email}: emails a one-time reset link.

    Always answers 204, whether or not the email belongs to an account, so the
    endpoint can't be used to find out who has one. Auto-generated addresses
    (on SCHOOL_DOMAIN) aren't real mailboxes, so those users are skipped; a
    school admin resets their passwords instead.
    """

    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request: Request) -> Response:
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user and not user.email.lower().endswith(f"@{settings.SCHOOL_DOMAIN}".lower()):
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            notify_password_reset(user, f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}")
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordResetConfirmView(APIView):
    """
    POST /api/v1/auth/password-reset/confirm/ {uid, token, new_password}: sets
    a new password. The token stops working once the password changes, and
    every existing session (refresh token) is revoked.
    """

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request: Request) -> Response:
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(data["uid"])), is_active=True)
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None
        if user is None or not default_token_generator.check_token(user, data["token"]):
            raise ValidationError({"detail": "This reset link is invalid or has expired."})
        try:
            validate_password(data["new_password"], user)
        except DjangoValidationError as exc:
            raise ValidationError({"new_password": list(exc.messages)})
        user.set_password(data["new_password"])
        user.save(update_fields=["password"])
        for outstanding in OutstandingToken.objects.filter(user=user):
            BlacklistedToken.objects.get_or_create(token=outstanding)
        return Response(status=status.HTTP_204_NO_CONTENT)


class LogoutView(APIView):
    """POST /api/v1/auth/logout/: blacklists the given refresh token."""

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
    """GET /api/v1/auth/me/: the authenticated user's own profile."""

    serializer_class = CurrentUserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class MyChildrenView(APIView):
    """GET /api/v1/parents/me/children/: the authenticated parent's own children."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role != User.Role.PARENT:
            raise PermissionDenied("Only parents can use this endpoint.")
        parent_profile = ParentProfile.objects.filter(user=user).first()
        if parent_profile is None:
            return Response([])
        children = parent_profile.children.select_related("user").all()
        return Response(StudentSerializer(children, many=True).data)


class StudentViewSet(ModelViewSet):
    queryset = StudentProfile.objects.select_related("user").all()
    serializer_class = StudentSerializer
    permission_classes = [IsSchoolAdmin]

    @action(detail=False, methods=["post"], url_path="import")
    def import_csv(self, request):
        upload = request.FILES.get("file")
        if not upload:
            raise ValidationError({"file": "A CSV file upload is required."})

        decoded = io.TextIOWrapper(upload.file, encoding="utf-8")
        reader = csv.DictReader(decoded)

        created, errors = [], []
        for i, row in enumerate(reader, start=2):  # row 1 is the header
            serializer = StudentSerializer(
                data={
                    "email": row.get("email", "").strip(),
                    "first_name": row.get("first_name", "").strip(),
                    "last_name": row.get("last_name", "").strip(),
                    "admission_no": row.get("admission_no", "").strip(),
                    "date_of_birth": row.get("date_of_birth") or None,
                    "gender": row.get("gender", "").strip(),
                },
            )
            if not serializer.is_valid():
                errors.append({"row": i, "errors": serializer.errors})
                continue
            try:
                with transaction.atomic():
                    serializer.save()
            except IntegrityError as exc:
                errors.append({"row": i, "errors": str(exc)})
            else:
                created.append(serializer.data)

        return Response({"created": created, "errors": errors}, status=status.HTTP_207_MULTI_STATUS)


class TeacherViewSet(ModelViewSet):
    queryset = TeacherProfile.objects.select_related("user").all()
    serializer_class = TeacherSerializer
    permission_classes = [IsSchoolAdmin]
