from django.db import models
from apps.core.models.base_model import BaseModel
from apps.catalogs.models.year import Year


SPANISH_MONTHS = {
    1: 'Enero',
    2: 'Febrero',
    3: 'Marzo',
    4: 'Abril',
    5: 'Mayo',
    6: 'Junio',
    7: 'Julio',
    8: 'Agosto',
    9: 'Septiembre',
    10: 'Octubre',
    11: 'Noviembre',
    12: 'Diciembre',
}


class Month(BaseModel):
    number = models.PositiveSmallIntegerField(verbose_name='Número de Mes')
    name = models.CharField(max_length=20, verbose_name='Nombre del Mes')
    year = models.ForeignKey(Year, on_delete=models.PROTECT, related_name='months', verbose_name='Año')

    class Meta:
        verbose_name = 'Mes'
        verbose_name_plural = 'Meses'
        db_table = 'month'
        ordering = ['-year__number', 'number']
        constraints = [
            models.UniqueConstraint(fields=['number', 'year'], name='unique_month_per_year'),
        ]

    def __str__(self):
        return f"{self.name} ({self.year.number})"
