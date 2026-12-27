from apps.morbilidad.services.report_exporters.base_exporter import BaseReportExporter
from apps.morbilidad.services.report_exporters.csv_exporter import CsvReportExporter
from apps.morbilidad.services.report_exporters.excel_exporter import ExcelReportExporter
from apps.morbilidad.services.report_exporters.json_exporter import JsonReportExporter


class ReportExporterFactory:
    """Factory Pattern para seleccionar la estrategia de exportación por formato."""

    _EXPORTERS: dict[str, type[BaseReportExporter]] = {
        'json': JsonReportExporter,
        'csv': CsvReportExporter,
        'xlsx': ExcelReportExporter,
    }

    @classmethod
    def get_exporter(cls, export_format: str) -> BaseReportExporter:
        key = (export_format or 'json').strip().lower()
        exporter_cls = cls._EXPORTERS.get(key)
        if not exporter_cls:
            valid = ', '.join(cls._EXPORTERS.keys())
            raise ValueError(f"Formato de exportación '{export_format}' no soportado. Válidos: {valid}.")
        return exporter_cls()
