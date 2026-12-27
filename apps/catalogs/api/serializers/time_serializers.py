from rest_framework import serializers
from apps.catalogs.models.year import Year
from apps.catalogs.models.month import Month
from apps.catalogs.models.week import Week


class YearSerializer(serializers.ModelSerializer):
    class Meta:
        model = Year
        fields = ['id', 'number']


class MonthSerializer(serializers.ModelSerializer):
    year_number = serializers.IntegerField(source='year.number', read_only=True)

    class Meta:
        model = Month
        fields = ['id', 'number', 'name', 'year', 'year_number']


class WeekSerializer(serializers.ModelSerializer):
    year_number = serializers.IntegerField(source='year.number', read_only=True)
    month_name = serializers.CharField(source='month.name', read_only=True)

    class Meta:
        model = Week
        fields = ['id', 'number', 'year', 'year_number', 'month', 'month_name', 'start_date', 'end_date']
