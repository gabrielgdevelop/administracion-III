from django.db import models
from apps.core.models.base_model import BaseModel


class CedulaPrefix(BaseModel):
    code = models.CharField(max_length=6, unique=True, verbose_name='Código')
    label = models.CharField(max_length=50, verbose_name='Descripción')

    class Meta:
        verbose_name = 'Prefijo de Cédula'
        verbose_name_plural = 'Prefijos de Cédula'
        db_table = 'cedula_prefix'
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.label}"
