from rest_framework import viewsets
from apps.catalogs.models.cedula_prefix import CedulaPrefix
from apps.catalogs.api.serializers.cedula_prefix_serializer import CedulaPrefixSerializer


class CedulaPrefixViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CedulaPrefix.objects.all()
    serializer_class = CedulaPrefixSerializer
