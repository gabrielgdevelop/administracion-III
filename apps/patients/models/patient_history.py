from django.db import models
from apps.core.models.base_history_model import BaseHistoryModel
from apps.patients.models.patient import Patient


class PatientHistory(BaseHistoryModel):
    TRACKED_FIELDS = ['prefix_id', 'cedula', 'nombre', 'apellido', 'fecha_nacimiento', 'is_active']

    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT,
        related_name='history',
        verbose_name='Paciente',
    )

    class Meta(BaseHistoryModel.Meta):
        verbose_name = 'Historial de Paciente'
        verbose_name_plural = 'Historiales de Pacientes'
        db_table = 'patient_history'

    def __str__(self):
        return f"Patient #{self.patient_id} - {self.action} ({self.changed_at:%Y-%m-%d %H:%M})"
