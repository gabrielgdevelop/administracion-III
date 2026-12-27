from datetime import date, timedelta
from apps.catalogs.models.year import Year
from apps.catalogs.models.month import Month, SPANISH_MONTHS
from apps.catalogs.models.week import Week


class TimeCatalogResolver:
    """
    Resuelve y garantiza la existencia de los catálogos de tiempo
    (Year, Month en español, Week ISO con rango lunes-viernes) para una fecha dada.
    """

    @classmethod
    def resolve_for_date(cls, target_date: date) -> tuple[Year, Month, Week]:
        iso_year, iso_week, iso_weekday = target_date.isocalendar()

        year_obj, _ = Year.objects.get_or_create(number=target_date.year)
        month_obj, _ = Month.objects.get_or_create(
            number=target_date.month,
            year=year_obj,
            defaults={'name': SPANISH_MONTHS[target_date.month]},
        )

        week_year_obj = year_obj
        if iso_year != target_date.year:
            week_year_obj, _ = Year.objects.get_or_create(number=iso_year)

        monday = target_date - timedelta(days=iso_weekday - 1)
        friday = monday + timedelta(days=4)

        week_obj, _ = Week.objects.get_or_create(
            number=iso_week,
            year=week_year_obj,
            defaults={
                'month': month_obj,
                'start_date': monday,
                'end_date': friday,
            },
        )

        return year_obj, month_obj, week_obj
