from rest_framework import serializers
from apps.morbilidad.models.morbilidad_history import MorbilidadHistory
from apps.morbilidad.models.detail_morbilidad_history import DetailMorbilidadHistory


class MorbilidadHistorySerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(
        source='changed_by.username',
        read_only=True,
        default=None,
    )

    class Meta:
        model = MorbilidadHistory
        fields = [
            'id',
            'morbilidad',
            'action',
            'source',
            'changed_by',
            'changed_by_username',
            'previous_data',
            'new_data',
            'changed_fields',
            'reason',
            'changed_at',
        ]


class DetailMorbilidadHistorySerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(
        source='changed_by.username',
        read_only=True,
        default=None,
    )

    class Meta:
        model = DetailMorbilidadHistory
        fields = [
            'id',
            'detail_morbilidad',
            'action',
            'source',
            'changed_by',
            'changed_by_username',
            'previous_data',
            'new_data',
            'changed_fields',
            'reason',
            'changed_at',
        ]
