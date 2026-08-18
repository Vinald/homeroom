from django.contrib import admin
from django.urls import include, path

from apps.academics.urls import urlpatterns as academics_urlpatterns
from apps.accounts.urls import auth_urlpatterns, people_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include(auth_urlpatterns)),
    path("api/v1/", include(people_urlpatterns)),
    path("api/v1/", include(academics_urlpatterns)),
]
