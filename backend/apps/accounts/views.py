import csv
import io

from django.db import IntegrityError, transaction
from rest_framework import generics, permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import ParentProfile, StudentProfile, TeacherProfile, User
from .serializers import CurrentUserSerializer, StudentSerializer, TeacherSerializer


class LoginView(TokenObtainPairView):
    """POST /api/v1/auth/login/: returns {access, refresh} on valid email/password."""

    # Per-IP limit on login attempts, against password guessing.
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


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
