from rest_framework import serializers
from apps.catalogs.models.morbilidad_status import MorbilidadStatus


class MorbilidadStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = MorbilidadStatus
        fields = ['id', 'code', 'name']
