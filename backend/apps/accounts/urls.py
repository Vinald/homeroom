from django.urls import path
from rest_framework.routers import SimpleRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import CurrentUserView, LoginView, LogoutView, MyChildrenView, StudentViewSet, TeacherViewSet

auth_urlpatterns = [
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("me/", CurrentUserView.as_view(), name="auth-me"),
]

people_router = SimpleRouter()
people_router.register("students", StudentViewSet, basename="student")
people_router.register("teachers", TeacherViewSet, basename="teacher")
people_urlpatterns = people_router.urls + [
    path("parents/me/children/", MyChildrenView.as_view(), name="parent-my-children"),
]
