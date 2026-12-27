from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/catalogs/', include('apps.catalogs.api.urls')),
    path('api/v1/patients/', include('apps.patients.api.urls')),
    path('api/v1/morbilidad/', include('apps.morbilidad.api.urls')),
]
