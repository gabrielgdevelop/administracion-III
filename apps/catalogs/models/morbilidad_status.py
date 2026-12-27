from django.db import models
from apps.core.models.base_model import BaseModel


class MorbilidadStatus(BaseModel):
    code = models.CharField(max_length=6, unique=True, verbose_name='Código')
    name = models.CharField(max_length=50, unique=True, verbose_name='Nombre')

    class Meta:
        verbose_name = 'Estado de Morbilidad'
        verbose_name_plural = 'Estados de Morbilidad'
        db_table = 'morbilidad_status'
        ordering = ['id']

    def __str__(self):
        return self.name
