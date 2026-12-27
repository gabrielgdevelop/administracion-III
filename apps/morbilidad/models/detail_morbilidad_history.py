from django.db import models
from apps.core.models.base_history_model import BaseHistoryModel
from apps.morbilidad.models.detail_morbilidad import DetailMorbilidad


class DetailMorbilidadHistory(BaseHistoryModel):
    TRACKED_FIELDS = ['morbilidad_id', 'patient_id', 'diagnostico', 'fecha', 'is_active']

    detail_morbilidad = models.ForeignKey(
        DetailMorbilidad,
        on_delete=models.PROTECT,
        related_name='history',
        verbose_name='Detalle de Morbilidad',
    )

    class Meta(BaseHistoryModel.Meta):
        verbose_name = 'Historial de Detalle de Morbilidad'
        verbose_name_plural = 'Historiales de Detalles de Morbilidad'
        db_table = 'detail_morbilidad_history'

    def __str__(self):
        return f"DetailMorbilidad #{self.detail_morbilidad_id} - {self.action} ({self.changed_at:%Y-%m-%d %H:%M})"
