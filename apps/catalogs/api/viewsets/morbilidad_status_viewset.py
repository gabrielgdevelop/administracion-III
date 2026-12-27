from rest_framework import viewsets
from apps.catalogs.models.morbilidad_status import MorbilidadStatus
from apps.catalogs.api.serializers.morbilidad_status_serializer import MorbilidadStatusSerializer


class MorbilidadStatusViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MorbilidadStatus.objects.all()
    serializer_class = MorbilidadStatusSerializer
