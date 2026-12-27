from django.core.management.base import BaseCommand
from apps.catalogs.models.cedula_prefix import CedulaPrefix
from apps.catalogs.models.morbilidad_status import MorbilidadStatus


CEDULA_PREFIXES = [
    ('V', 'Venezolano'),
    ('E', 'Extranjero'),
    ('P', 'Pasaporte'),
    ('V-FP', 'V (Firma personal)'),
]

MORBILIDAD_STATUSES = [
    ('PEND', 'Pendiente'),
    ('VAL', 'Validado'),
    ('REP', 'Reportado'),
]


class Command(BaseCommand):
    help = 'Pobla los catálogos fijos del sistema (prefijos de cédula y estados de morbilidad).'

    def handle(self, *args, **options):
        for code, label in CEDULA_PREFIXES:
            obj, created = CedulaPrefix.all_objects.get_or_create(
                code=code,
                defaults={'label': label, 'is_active': True},
            )
            estado = 'creado' if created else 'ya existía'
            self.stdout.write(f"Prefijo {obj.code} ({obj.label}): {estado}")

        for code, name in MORBILIDAD_STATUSES:
            obj, created = MorbilidadStatus.all_objects.get_or_create(
                code=code,
                defaults={'name': name, 'is_active': True},
            )
            estado = 'creado' if created else 'ya existía'
            self.stdout.write(f"Estado {obj.code} ({obj.name}): {estado}")

        self.stdout.write(self.style.SUCCESS('Catálogos fijos sincronizados correctamente.'))
