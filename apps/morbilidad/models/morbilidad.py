from django.db import models
from apps.core.models.base_model import BaseModel
from apps.catalogs.models.morbilidad_status import MorbilidadStatus
from apps.catalogs.models.year import Year
from apps.catalogs.models.month import Month
from apps.catalogs.models.week import Week


class Morbilidad(BaseModel):
    week = models.OneToOneField(
        Week,
        on_delete=models.PROTECT,
        related_name='morbilidad',
        verbose_name='Semana',
    )
    month = models.ForeignKey(
        Month,
        on_delete=models.PROTECT,
        related_name='morbilidades',
        verbose_name='Mes',
    )
    year = models.ForeignKey(
        Year,
        on_delete=models.PROTECT,
        related_name='morbilidades',
        verbose_name='Año',
    )
    status = models.ForeignKey(
        MorbilidadStatus,
        on_delete=models.PROTECT,
        related_name='morbilidades',
        verbose_name='Estado',
    )

    class Meta:
        verbose_name = 'Morbilidad Semanal'
        verbose_name_plural = 'Morbilidades Semanales'
        db_table = 'morbilidad'
        ordering = ['-year__number', '-week__number']

    def __str__(self):
        return f"Morbilidad Semana {self.week.number} ({self.year.number}) - {self.status.name}"
