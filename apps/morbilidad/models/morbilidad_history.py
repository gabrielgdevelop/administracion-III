from django.db import models
from apps.core.models.base_history_model import BaseHistoryModel
from apps.morbilidad.models.morbilidad import Morbilidad


class MorbilidadHistory(BaseHistoryModel):
    TRACKED_FIELDS = ['week_id', 'month_id', 'year_id', 'status_id', 'is_active']

    morbilidad = models.ForeignKey(
        Morbilidad,
        on_delete=models.PROTECT,
        related_name='history',
        verbose_name='Morbilidad Semanal',
    )

    class Meta(BaseHistoryModel.Meta):
        verbose_name = 'Historial de Morbilidad Semanal'
        verbose_name_plural = 'Historiales de Morbilidad Semanal'
        db_table = 'morbilidad_history'

    def __str__(self):
        return f"Morbilidad #{self.morbilidad_id} - {self.action} ({self.changed_at:%Y-%m-%d %H:%M})"
