from django.urls import include, path
from rest_framework.routers import DefaultRouter
from apps.morbilidad.api.viewsets.detail_morbilidad_viewset import DetailMorbilidadViewSet
from apps.morbilidad.api.viewsets.morbilidad_viewset import MorbilidadViewSet

router = DefaultRouter()
router.register(r'detalles', DetailMorbilidadViewSet, basename='morbilidad-detalle')
router.register(r'semanas', MorbilidadViewSet, basename='morbilidad-semana')

urlpatterns = [
    path('', include(router.urls)),
]
