from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.academics.urls import urlpatterns as academics_urlpatterns
from apps.accounts.urls import auth_urlpatterns, people_urlpatterns
from apps.assessments.urls import urlpatterns as assessments_urlpatterns
from apps.assistant.urls import urlpatterns as assistant_urlpatterns
from apps.attendance.urls import urlpatterns as attendance_urlpatterns
from apps.billing.urls import urlpatterns as billing_urlpatterns
from apps.core.urls import urlpatterns as core_urlpatterns
from apps.finance.urls import urlpatterns as finance_urlpatterns
from apps.tenants.urls import urlpatterns as tenants_urlpatterns
from apps.website.urls import urlpatterns as website_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include(auth_urlpatterns)),
    path("api/v1/", include(people_urlpatterns)),
    path("api/v1/", include(academics_urlpatterns)),
    path("api/v1/", include(attendance_urlpatterns)),
    path("api/v1/", include(assessments_urlpatterns)),
    path("api/v1/", include(finance_urlpatterns)),
    path("api/v1/", include(website_urlpatterns)),
    path("api/v1/", include(tenants_urlpatterns)),
    path("api/v1/", include(billing_urlpatterns)),
    path("api/v1/", include(core_urlpatterns)),
    path("api/v1/", include(assistant_urlpatterns)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
