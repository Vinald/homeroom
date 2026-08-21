import csv
import io

from django.db import IntegrityError, transaction
from rest_framework import generics, permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.core.viewsets import TenantScopedModelViewSet
from apps.tenants.models import School

from .models import ParentProfile, StudentProfile, TeacherProfile, User
from .serializers import CurrentUserSerializer, StudentSerializer, TeacherSerializer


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


class MyChildrenView(APIView):
    """GET /api/v1/parents/me/children/ — the authenticated parent's own children."""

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


class SchoolScopedPersonViewSetMixin:
    """
    Shared create/update plumbing for StudentViewSet/TeacherViewSet: both
    create a User + profile pair scoped to a school, resolved the same way
    TenantScopedModelViewSet resolves it (own school for school_admin,
    ?school=/body "school" for platform_admin).
    """

    def _resolve_school(self):
        user = self.request.user
        if user.role == User.Role.PLATFORM_ADMIN:
            school_id = self.request.data.get("school") or self.request.query_params.get("school")
            if not school_id:
                raise ValidationError({"school": "Required for the platform admin."})
            school = School.objects.filter(pk=school_id).first()
            if not school:
                raise ValidationError({"school": "No school with that id."})
            return school
        return user.school

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["school"] = self._resolve_school()
        return context

    def perform_create(self, serializer):
        serializer.save()


class StudentViewSet(SchoolScopedPersonViewSetMixin, TenantScopedModelViewSet):
    queryset = StudentProfile.objects.select_related("user").all()
    serializer_class = StudentSerializer

    def perform_create(self, serializer):
        from apps.billing.services import enforce_student_limit

        enforce_student_limit(self._resolve_school())
        serializer.save()

    @action(detail=False, methods=["post"], url_path="import")
    def import_csv(self, request):
        upload = request.FILES.get("file")
        if not upload:
            raise ValidationError({"file": "A CSV file upload is required."})

        from apps.billing.services import enforce_student_limit

        school = self._resolve_school()
        decoded = io.TextIOWrapper(upload.file, encoding="utf-8")
        reader = csv.DictReader(decoded)

        created, errors = [], []
        for i, row in enumerate(reader, start=2):  # row 1 is the header
            try:
                enforce_student_limit(school, additional=1)
            except ValidationError as exc:
                errors.append({"row": i, "errors": exc.detail})
                continue
            serializer = StudentSerializer(
                data={
                    "email": row.get("email", "").strip(),
                    "first_name": row.get("first_name", "").strip(),
                    "last_name": row.get("last_name", "").strip(),
                    "admission_no": row.get("admission_no", "").strip(),
                    "date_of_birth": row.get("date_of_birth") or None,
                    "gender": row.get("gender", "").strip(),
                },
                context={"school": school},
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


class TeacherViewSet(SchoolScopedPersonViewSetMixin, TenantScopedModelViewSet):
    queryset = TeacherProfile.objects.select_related("user").all()
    serializer_class = TeacherSerializer
