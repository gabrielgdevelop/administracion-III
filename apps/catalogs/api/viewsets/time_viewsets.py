from rest_framework import viewsets
from apps.catalogs.models.year import Year
from apps.catalogs.models.month import Month
from apps.catalogs.models.week import Week
from apps.catalogs.api.serializers.time_serializers import (
    YearSerializer,
    MonthSerializer,
    WeekSerializer,
)


class YearViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Year.objects.all()
    serializer_class = YearSerializer


class MonthViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MonthSerializer

    def get_queryset(self):
        queryset = Month.objects.select_related('year').all()
        year = self.request.query_params.get('year')
        if year:
            queryset = queryset.filter(year__number=year)
        return queryset


class WeekViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = WeekSerializer

    def get_queryset(self):
        queryset = Week.objects.select_related('year', 'month').all()
        year = self.request.query_params.get('year')
        month = self.request.query_params.get('month')
        if year:
            queryset = queryset.filter(year__number=year)
        if month:
            queryset = queryset.filter(month__number=month)
        return queryset
