from django.db import models
from apps.core.models.base_model import BaseModel
from apps.catalogs.models.year import Year
from apps.catalogs.models.month import Month


class Week(BaseModel):
    number = models.PositiveSmallIntegerField(verbose_name='Número de Semana')
    year = models.ForeignKey(Year, on_delete=models.PROTECT, related_name='weeks', verbose_name='Año')
    month = models.ForeignKey(Month, on_delete=models.PROTECT, related_name='weeks', verbose_name='Mes')
    start_date = models.DateField(null=True, blank=True, verbose_name='Inicio de Semana')
    end_date = models.DateField(null=True, blank=True, verbose_name='Fin de Semana')

    class Meta:
        verbose_name = 'Semana'
        verbose_name_plural = 'Semanas'
        db_table = 'week'
        ordering = ['-year__number', 'number']
        constraints = [
            models.UniqueConstraint(fields=['number', 'year'], name='unique_week_per_year'),
        ]

    def __str__(self):
        return f"Semana {self.number} ({self.month.name} - {self.year.number})"
