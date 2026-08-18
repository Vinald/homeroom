from django.contrib import admin
from django.urls import include, path

from apps.academics.urls import urlpatterns as academics_urlpatterns
from apps.accounts.urls import auth_urlpatterns, people_urlpatterns
from apps.assessments.urls import urlpatterns as assessments_urlpatterns
from apps.attendance.urls import urlpatterns as attendance_urlpatterns
from apps.finance.urls import urlpatterns as finance_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include(auth_urlpatterns)),
    path("api/v1/", include(people_urlpatterns)),
    path("api/v1/", include(academics_urlpatterns)),
    path("api/v1/", include(attendance_urlpatterns)),
    path("api/v1/", include(assessments_urlpatterns)),
    path("api/v1/", include(finance_urlpatterns)),
]
