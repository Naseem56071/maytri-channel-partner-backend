from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from config.api import api

urlpatterns = [

    path("admin/", admin.site.urls),
    path('api/', api.urls),

    path("", include("apps.accounts.urls")),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)