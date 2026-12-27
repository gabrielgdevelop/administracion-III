from django.conf import settings
from django.db import models


class AuditAction(models.TextChoices):
    CREATE = 'CREATE', 'Creación'
    UPDATE = 'UPDATE', 'Actualización'
    SOFT_DELETE = 'SOFT_DELETE', 'Desactivación (Soft Delete)'
    RESTORE = 'RESTORE', 'Restauración'


class AuditSource(models.TextChoices):
    TELEGRAM = 'TELEGRAM', 'Bot de Telegram'
    API = 'API', 'API REST'
    SYSTEM = 'SYSTEM', 'Sistema'


class BaseHistoryModel(models.Model):
    action = models.CharField(
        max_length=15,
        choices=AuditAction.choices,
        db_index=True,
        verbose_name='Acción',
    )
    source = models.CharField(
        max_length=15,
        choices=AuditSource.choices,
        default=AuditSource.API,
        verbose_name='Origen',
    )
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='%(class)s_changes',
        verbose_name='Modificado por',
    )
    previous_data = models.JSONField(null=True, blank=True, verbose_name='Datos anteriores')
    new_data = models.JSONField(null=True, blank=True, verbose_name='Datos nuevos')
    changed_fields = models.JSONField(default=list, blank=True, verbose_name='Campos modificados')
    reason = models.TextField(blank=True, default='', verbose_name='Motivo del cambio')
    changed_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name='Fecha del cambio')

    class Meta:
        abstract = True
        ordering = ['-changed_at']

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise PermissionError('Los registros históricos son inmutables y no pueden modificarse.')
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionError('Los registros históricos son inmutables y no pueden eliminarse.')
