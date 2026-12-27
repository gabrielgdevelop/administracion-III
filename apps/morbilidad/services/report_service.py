from collections import Counter
from django.db.models import QuerySet
from apps.catalogs.models.month import SPANISH_MONTHS
from apps.morbilidad.models.detail_morbilidad import DetailMorbilidad
from apps.morbilidad.models.morbilidad import Morbilidad


class MorbilidadReportService:
    """
    Construye la estructura consolidada de interoperabilidad semanal o mensual
    desacoplada del formato de exportación (JSON, CSV, XLSX, futuro PDF).
    """

    @classmethod
    def build_weekly_report(cls, *, year: int, week: int) -> dict:
        morbilidad = (
            Morbilidad.objects.select_related('week', 'month', 'year', 'status')
            .filter(year__number=year, week__number=week)
            .first()
        )
        if not morbilidad:
            raise LookupError(f'No existe morbilidad registrada para la semana {week} del año {year}.')

        detalles = (
            DetailMorbilidad.objects.filter(morbilidad=morbilidad)
            .select_related('patient', 'patient__prefix')
            .order_by('fecha', 'id')
        )

        metadata = {
            'tipo_reporte': 'semanal',
            'anio': morbilidad.year.number,
            'mes': morbilidad.month.name,
            'semana': morbilidad.week.number,
            'fecha_inicio': morbilidad.week.start_date.isoformat() if morbilidad.week.start_date else None,
            'fecha_fin': morbilidad.week.end_date.isoformat() if morbilidad.week.end_date else None,
            'estado': morbilidad.status.name,
            'estado_codigo': morbilidad.status.code,
        }
        return cls._assemble_payload(metadata, detalles)

    @classmethod
    def build_monthly_report(cls, *, year: int, month: int) -> dict:
        detalles = (
            DetailMorbilidad.objects.filter(
                morbilidad__year__number=year,
                morbilidad__month__number=month,
                morbilidad__is_active=True,
            )
            .select_related('patient', 'patient__prefix', 'morbilidad__week')
            .order_by('fecha', 'id')
        )
        if not detalles.exists():
            month_name = SPANISH_MONTHS.get(month, str(month))
            raise LookupError(f'No existen registros de morbilidad para {month_name} del año {year}.')

        metadata = {
            'tipo_reporte': 'mensual',
            'anio': year,
            'mes_numero': month,
            'mes': SPANISH_MONTHS.get(month, str(month)),
        }
        return cls._assemble_payload(metadata, detalles)

    @classmethod
    def _assemble_payload(cls, metadata: dict, detalles: QuerySet) -> dict:
        registros = []
        pacientes_ids = set()
        por_dia = Counter()
        diagnosticos = Counter()

        for d in detalles:
            pacientes_ids.add(d.patient_id)
            fecha_iso = d.fecha.isoformat()
            por_dia[fecha_iso] += 1
            diagnosticos[d.diagnostico.strip()] += 1
            registros.append({
                'id_detalle': d.id,
                'fecha': fecha_iso,
                'prefijo': d.patient.prefix.code,
                'cedula': d.patient.cedula,
                'documento': d.patient.documento_completo,
                'nombre': d.patient.nombre,
                'apellido': d.patient.apellido,
                'fecha_nacimiento': (
                    d.patient.fecha_nacimiento.isoformat() if d.patient.fecha_nacimiento else None
                ),
                'edad': d.patient.edad,
                'diagnostico': d.diagnostico,
            })

        resumen = {
            'total_atenciones': len(registros),
            'pacientes_unicos': len(pacientes_ids),
            'atenciones_por_dia': dict(sorted(por_dia.items())),
            'top_diagnosticos': [
                {'diagnostico': diag, 'cantidad': count}
                for diag, count in diagnosticos.most_common(10)
            ],
        }

        return {
            'metadata': metadata,
            'resumen': resumen,
            'registros': registros,
        }
