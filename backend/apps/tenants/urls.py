from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import MySchoolView, SchoolViewSet

router = SimpleRouter()
router.register("schools", SchoolViewSet, basename="school")

urlpatterns = [
    path("schools/me/", MySchoolView.as_view(), name="my-school"),
] + router.urls
