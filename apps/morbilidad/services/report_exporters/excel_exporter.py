from io import BytesIO
import pandas as pd
from django.http import HttpResponse
from apps.morbilidad.services.report_exporters.base_exporter import BaseReportExporter


class ExcelReportExporter(BaseReportExporter):
    def export(self, report_data: dict, filename_prefix: str) -> HttpResponse:
        buffer = BytesIO()
        metadata = report_data.get('metadata', {})
        resumen = report_data.get('resumen', {})
        registros = report_data.get('registros', [])

        resumen_rows = [
            {'Indicador': k, 'Valor': str(v)}
            for k, v in metadata.items()
        ] + [
            {'Indicador': 'total_atenciones', 'Valor': resumen.get('total_atenciones', 0)},
            {'Indicador': 'pacientes_unicos', 'Valor': resumen.get('pacientes_unicos', 0)},
        ]

        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            pd.DataFrame(resumen_rows).to_excel(writer, sheet_name='Resumen', index=False)
            pd.DataFrame(registros).to_excel(writer, sheet_name='Registros', index=False)

        buffer.seek(0)
        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = f'attachment; filename="{filename_prefix}.xlsx"'
        return response
