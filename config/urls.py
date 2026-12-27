from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/catalogs/', include('apps.catalogs.api.urls')),
]
