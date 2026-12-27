import re
from apps.catalogs.models.cedula_prefix import CedulaPrefix


class CedulaParser:
    """
    Parsea documentos con formato [prefijo][cedula] (ej: V32235546, V-32235546,
    E12345678, P98765432, V-FP12345678) separando el prefijo del número puro.
    """

    @classmethod
    def parse(cls, raw_value) -> tuple[CedulaPrefix, str]:
        if raw_value is None:
            raise ValueError("La cédula no puede estar vacía.")

        cleaned = str(raw_value).strip().upper()
        if not cleaned or cleaned == 'NAN':
            raise ValueError("La cédula no puede estar vacía.")

        prefixes = sorted(
            CedulaPrefix.objects.all(),
            key=lambda p: len(p.code),
            reverse=True,
        )
        if not prefixes:
            raise ValueError(
                "No existen prefijos de cédula cargados en BD. Ejecute 'python manage.py seed_catalogs'."
            )

        for prefix in prefixes:
            if cleaned.startswith(prefix.code.upper()):
                remainder = cleaned[len(prefix.code):].lstrip(' -')
                if not re.fullmatch(r'\d+', remainder):
                    raise ValueError(
                        f"Cédula inválida '{raw_value}'. Después del prefijo '{prefix.code}' solo se permiten números."
                    )
                return prefix, remainder

        valid_codes = ', '.join(p.code for p in prefixes)
        raise ValueError(
            f"Prefijo de cédula no reconocido en '{raw_value}'. "
            f"Use el formato [prefijo][cedula] con alguno de: {valid_codes}."
        )
