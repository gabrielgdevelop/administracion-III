from datetime import date
from django.core.validators import RegexValidator
from django.db import models
from apps.core.models.base_model import BaseModel
from apps.catalogs.models.cedula_prefix import CedulaPrefix


only_digits_validator = RegexValidator(
    regex=r'^\d+$',
    message='La cédula debe contener únicamente dígitos numéricos.',
)


class Patient(BaseModel):
    prefix = models.ForeignKey(
        CedulaPrefix,
        on_delete=models.PROTECT,
        related_name='patients',
        verbose_name='Prefijo de Cédula',
    )
    cedula = models.CharField(
        max_length=15,
        validators=[only_digits_validator],
        db_index=True,
        verbose_name='Cédula',
    )
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    apellido = models.CharField(max_length=100, verbose_name='Apellido')
    fecha_nacimiento = models.DateField(
        null=True,
        blank=True,
        verbose_name='Fecha de Nacimiento',
    )

    class Meta:
        verbose_name = 'Paciente'
        verbose_name_plural = 'Pacientes'
        db_table = 'patient'
        ordering = ['apellido', 'nombre']
        constraints = [
            models.UniqueConstraint(
                fields=['prefix', 'cedula'],
                name='unique_patient_document',
            ),
        ]

    @property
    def documento_completo(self) -> str:
        return f"{self.prefix.code}{self.cedula}"

    @property
    def edad(self) -> int | None:
        if not self.fecha_nacimiento:
            return None
        today = date.today()
        return (
            today.year
            - self.fecha_nacimiento.year
            - ((today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day))
        )

    def __str__(self):
        return f"{self.prefix.code}-{self.cedula} | {self.nombre} {self.apellido}"
