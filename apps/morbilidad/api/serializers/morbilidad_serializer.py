from rest_framework import serializers
from apps.catalogs.models.morbilidad_status import MorbilidadStatus
from apps.morbilidad.models.morbilidad import Morbilidad
from apps.morbilidad.api.serializers.detail_morbilidad_serializer import DetailMorbilidadSerializer


class MorbilidadListSerializer(serializers.ModelSerializer):
    week_number = serializers.IntegerField(source='week.number', read_only=True)
    week_start_date = serializers.DateField(source='week.start_date', read_only=True)
    week_end_date = serializers.DateField(source='week.end_date', read_only=True)
    month_number = serializers.IntegerField(source='month.number', read_only=True)
    month_name = serializers.CharField(source='month.name', read_only=True)
    year_number = serializers.IntegerField(source='year.number', read_only=True)
    status_code = serializers.CharField(source='status.code', read_only=True)
    status_name = serializers.CharField(source='status.name', read_only=True)
    total_atenciones = serializers.SerializerMethodField()

    class Meta:
        model = Morbilidad
        fields = [
            'id',
            'week',
            'week_number',
            'week_start_date',
            'week_end_date',
            'month',
            'month_number',
            'month_name',
            'year',
            'year_number',
            'status',
            'status_code',
            'status_name',
            'total_atenciones',
            'is_active',
            'created_at',
            'updated_at',
        ]

    def get_total_atenciones(self, obj) -> int:
        return obj.detalles.filter(is_active=True).count()


class MorbilidadDetailSerializer(MorbilidadListSerializer):
    detalles = serializers.SerializerMethodField()

    class Meta(MorbilidadListSerializer.Meta):
        fields = MorbilidadListSerializer.Meta.fields + ['detalles']

    def get_detalles(self, obj):
        qs = obj.detalles.filter(is_active=True).select_related('patient', 'patient__prefix')
        return DetailMorbilidadSerializer(qs, many=True).data


class ChangeMorbilidadStatusSerializer(serializers.Serializer):
    status_code = serializers.CharField(max_length=6)
    reason = serializers.CharField(required=False, allow_blank=True, default='')

    def validate_status_code(self, value):
        code = value.strip().upper()
        try:
            return MorbilidadStatus.objects.get(code=code)
        except MorbilidadStatus.DoesNotExist as exc:
            raise serializers.ValidationError(
                f"Estado '{value}' no encontrado. Códigos válidos: PEND, VAL, REP."
            ) from exc
