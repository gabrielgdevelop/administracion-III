from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.morbilidad.api.viewsets.detail_morbilidad_viewset import DetailMorbilidadViewSet
from apps.morbilidad.api.viewsets.morbilidad_viewset import MorbilidadViewSet
from apps.morbilidad.api.viewsets.report_viewset import MorbilidadReportViewSet

router = DefaultRouter()
router.register(r'detalles', DetailMorbilidadViewSet, basename='morbilidad-detalle')
router.register(r'semanas', MorbilidadViewSet, basename='morbilidad-semana')
router.register(r'reportes', MorbilidadReportViewSet, basename='morbilidad-reporte')

urlpatterns = [
    path('', include(router.urls)),
]
