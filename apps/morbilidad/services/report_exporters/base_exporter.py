from abc import ABC, abstractmethod
from django.http import HttpResponse


class BaseReportExporter(ABC):
    """Interfaz base (Strategy Pattern) para exportadores de reportes."""

    @abstractmethod
    def export(self, report_data: dict, filename_prefix: str) -> HttpResponse:
        raise NotImplementedError
