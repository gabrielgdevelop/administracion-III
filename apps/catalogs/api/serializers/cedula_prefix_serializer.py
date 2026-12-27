from rest_framework import serializers
from apps.catalogs.models.cedula_prefix import CedulaPrefix


class CedulaPrefixSerializer(serializers.ModelSerializer):
    class Meta:
        model = CedulaPrefix
        fields = ['id', 'code', 'label']
