import csv
from django.http import HttpResponse
from apps.morbilidad.services.report_exporters.base_exporter import BaseReportExporter


class CsvReportExporter(BaseReportExporter):
    COLUMNS = [
        'fecha',
        'prefijo',
        'cedula',
        'nombre',
        'apellido',
        'fecha_nacimiento',
        'edad',
        'diagnostico',
    ]

    def export(self, report_data: dict, filename_prefix: str) -> HttpResponse:
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="{filename_prefix}.csv"'

        writer = csv.DictWriter(response, fieldnames=self.COLUMNS, extrasaction='ignore')
        writer.writeheader()
        for row in report_data.get('registros', []):
            writer.writerow(row)
        return response
