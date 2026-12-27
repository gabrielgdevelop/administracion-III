from rest_framework import status
from rest_framework.response import Response
from apps.morbilidad.services.report_exporters.base_exporter import BaseReportExporter


class JsonReportExporter(BaseReportExporter):
    def export(self, report_data: dict, filename_prefix: str):
        return Response(report_data, status=status.HTTP_200_OK)
