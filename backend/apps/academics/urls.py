from rest_framework.routers import SimpleRouter

from .views import (
    AcademicYearViewSet,
    ClassSubjectTeacherViewSet,
    EnrollmentViewSet,
    SchoolClassViewSet,
    SectionViewSet,
    SubjectViewSet,
)

router = SimpleRouter()
router.register("academic-years", AcademicYearViewSet, basename="academic-year")
router.register("classes", SchoolClassViewSet, basename="class")
router.register("sections", SectionViewSet, basename="section")
router.register("subjects", SubjectViewSet, basename="subject")
router.register("enrollments", EnrollmentViewSet, basename="enrollment")
router.register("class-subject-teachers", ClassSubjectTeacherViewSet, basename="class-subject-teacher")

urlpatterns = router.urls
