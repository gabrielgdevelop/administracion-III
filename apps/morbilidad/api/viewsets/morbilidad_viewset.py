from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.models.base_history_model import AuditAction, AuditSource
from apps.core.services.audit_service import AuditService
from apps.morbilidad.models.morbilidad import Morbilidad
from apps.morbilidad.models.morbilidad_history import MorbilidadHistory
from apps.morbilidad.api.serializers.morbilidad_serializer import (
    MorbilidadListSerializer,
    MorbilidadDetailSerializer,
    ChangeMorbilidadStatusSerializer,
)
from apps.morbilidad.api.serializers.morbilidad_history_serializer import MorbilidadHistorySerializer


class MorbilidadViewSet(viewsets.ReadOnlyModelViewSet):
    def get_queryset(self):
        queryset = Morbilidad.objects.select_related(
            'week',
            'month',
            'year',
            'status',
        ).all()

        year = self.request.query_params.get('year')
        month = self.request.query_params.get('month')
        week = self.request.query_params.get('week')
        status_code = self.request.query_params.get('status')

        if year:
            queryset = queryset.filter(year__number=year)
        if month:
            queryset = queryset.filter(month__number=month)
        if week:
            queryset = queryset.filter(week__number=week)
        if status_code:
            queryset = queryset.filter(status__code__iexact=status_code.strip())

        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return MorbilidadDetailSerializer
        return MorbilidadListSerializer

    @action(detail=True, methods=['patch'], url_path='cambiar-estado')
    @transaction.atomic
    def change_status(self, request, pk=None):
        instance = self.get_object()
        serializer = ChangeMorbilidadStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data['status_code']
        reason = serializer.validated_data.get('reason', '')

        previous_data = AuditService.extract_snapshot(instance, MorbilidadHistory.TRACKED_FIELDS)
        instance.status = new_status
        instance.save(update_fields=['status', 'updated_at'])
        new_data = AuditService.extract_snapshot(instance, MorbilidadHistory.TRACKED_FIELDS)

        AuditService.record(
            history_model=MorbilidadHistory,
            fk_field='morbilidad',
            instance=instance,
            action=AuditAction.UPDATE,
            source=AuditSource.API,
            previous_data=previous_data,
            new_data=new_data,
            changed_by=request.user,
            reason=reason or f'Cambio de estado a {new_status.name}',
        )

        return Response(MorbilidadDetailSerializer(instance).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], url_path='history')
    def history(self, request, pk=None):
        instance = get_object_or_404(Morbilidad.all_objects, pk=pk)
        queryset = instance.history.select_related('changed_by').all()
        serializer = MorbilidadHistorySerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
