from rest_framework import serializers
from apps.patients.models.patient_history import PatientHistory


class PatientHistorySerializer(serializers.ModelSerializer):
    changed_by_username = serializers.CharField(
        source='changed_by.username',
        read_only=True,
        default=None,
    )

    class Meta:
        model = PatientHistory
        fields = [
            'id',
            'patient',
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
