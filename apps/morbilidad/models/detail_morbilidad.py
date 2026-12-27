from django.db import models
from apps.core.models.base_model import BaseModel
from apps.morbilidad.models.morbilidad import Morbilidad
from apps.patients.models.patient import Patient


class DetailMorbilidad(BaseModel):
    morbilidad = models.ForeignKey(
        Morbilidad,
        on_delete=models.PROTECT,
        related_name='detalles',
        verbose_name='Morbilidad Semanal',
    )
    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT,
        related_name='atenciones',
        verbose_name='Paciente',
    )
    diagnostico = models.TextField(verbose_name='Diagnóstico')
    fecha = models.DateField(db_index=True, verbose_name='Fecha de Atención')

    class Meta:
        verbose_name = 'Detalle de Morbilidad'
        verbose_name_plural = 'Detalles de Morbilidad'
        db_table = 'detail_morbilidad'
        ordering = ['-fecha', '-created_at']

    def __str__(self):
        return f"{self.patient} - {self.diagnostico} ({self.fecha})"
