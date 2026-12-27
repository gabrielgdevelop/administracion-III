from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.catalogs.api.viewsets.cedula_prefix_viewset import CedulaPrefixViewSet
from apps.catalogs.api.viewsets.morbilidad_status_viewset import MorbilidadStatusViewSet
from apps.catalogs.api.viewsets.time_viewsets import YearViewSet, MonthViewSet, WeekViewSet

router = DefaultRouter()
router.register(r'prefixes', CedulaPrefixViewSet, basename='cedula-prefix')
router.register(r'statuses', MorbilidadStatusViewSet, basename='morbilidad-status')
router.register(r'years', YearViewSet, basename='year')
router.register(r'months', MonthViewSet, basename='month')
router.register(r'weeks', WeekViewSet, basename='week')

urlpatterns = [
    path('', include(router.urls)),
]
