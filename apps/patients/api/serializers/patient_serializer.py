from rest_framework import serializers
from apps.patients.models.patient import Patient


class PatientSerializer(serializers.ModelSerializer):
    prefix_code = serializers.CharField(source='prefix.code', read_only=True)
    prefix_label = serializers.CharField(source='prefix.label', read_only=True)
    documento_completo = serializers.CharField(read_only=True)
    edad = serializers.IntegerField(read_only=True)
    reason = serializers.CharField(write_only=True, required=False, allow_blank=True, default='')

    class Meta:
        model = Patient
        fields = [
            'id',
            'prefix',
            'prefix_code',
            'prefix_label',
            'cedula',
            'documento_completo',
            'nombre',
            'apellido',
            'fecha_nacimiento',
            'edad',
            'is_active',
            'created_at',
            'updated_at',
            'reason',
        ]
        read_only_fields = ['id', 'is_active', 'created_at', 'updated_at']

    def create(self, validated_data):
        validated_data.pop('reason', None)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data.pop('reason', None)
        return super().update(instance, validated_data)
