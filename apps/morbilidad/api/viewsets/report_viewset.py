from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.morbilidad.services.report_service import MorbilidadReportService
from apps.morbilidad.services.report_exporters.exporter_factory import ReportExporterFactory


class MorbilidadReportViewSet(viewsets.ViewSet):
    """
    Endpoints de reportes consolidados (semanal y mensual).
    Soporta ?export=json|csv|xlsx sin colisionar con el ?format= nativo de DRF.
    """

    @staticmethod
    def _parse_int_param(request, name: str) -> int:
        raw = request.query_params.get(name)
        if raw is None or not str(raw).strip().isdigit():
            raise ValueError(f"El parámetro '{name}' es obligatorio y debe ser numérico.")
        return int(raw)

    @action(detail=False, methods=['get'], url_path='semanal')
    def weekly(self, request):
        try:
            year = self._parse_int_param(request, 'year')
            week = self._parse_int_param(request, 'week')
            export_format = request.query_params.get('export', 'json')
            exporter = ReportExporterFactory.get_exporter(export_format)
            report_data = MorbilidadReportService.build_weekly_report(year=year, week=week)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except LookupError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)

        return exporter.export(report_data, filename_prefix=f'reporte_semanal_{year}_S{week}')

    @action(detail=False, methods=['get'], url_path='mensual')
    def monthly(self, request):
        try:
            year = self._parse_int_param(request, 'year')
            month = self._parse_int_param(request, 'month')
            if not 1 <= month <= 12:
                raise ValueError("El parámetro 'month' debe estar entre 1 y 12.")
            export_format = request.query_params.get('export', 'json')
            exporter = ReportExporterFactory.get_exporter(export_format)
            report_data = MorbilidadReportService.build_monthly_report(year=year, month=month)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except LookupError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_404_NOT_FOUND)

        return exporter.export(report_data, filename_prefix=f'reporte_mensual_{year}_M{month:02d}')
