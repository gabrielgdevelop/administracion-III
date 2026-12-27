from apps.morbilidad.api.serializers.detail_morbilidad_serializer import DetailMorbilidadSerializer
from apps.morbilidad.api.serializers.morbilidad_serializer import (
    MorbilidadListSerializer,
    MorbilidadDetailSerializer,
    ChangeMorbilidadStatusSerializer,
)
from apps.morbilidad.api.serializers.morbilidad_history_serializer import (
    MorbilidadHistorySerializer,
    DetailMorbilidadHistorySerializer,
)

__all__ = [
    'DetailMorbilidadSerializer',
    'MorbilidadListSerializer',
    'MorbilidadDetailSerializer',
    'ChangeMorbilidadStatusSerializer',
    'MorbilidadHistorySerializer',
    'DetailMorbilidadHistorySerializer',
]
