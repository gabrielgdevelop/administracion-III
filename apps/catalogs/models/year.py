from django.db import models
from apps.core.models.base_model import BaseModel


class Year(BaseModel):
    number = models.PositiveSmallIntegerField(unique=True, verbose_name='Año')

    class Meta:
        verbose_name = 'Año'
        verbose_name_plural = 'Años'
        db_table = 'year'
        ordering = ['-number']

    def __str__(self):
        return str(self.number)
