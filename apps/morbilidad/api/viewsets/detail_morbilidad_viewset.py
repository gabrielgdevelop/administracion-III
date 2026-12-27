from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.models.base_history_model import AuditAction, AuditSource
from apps.core.services.audit_service import AuditService
from apps.morbilidad.models.detail_morbilidad import DetailMorbilidad
from apps.morbilidad.models.detail_morbilidad_history import DetailMorbilidadHistory
from apps.morbilidad.api.serializers.detail_morbilidad_serializer import DetailMorbilidadSerializer
from apps.morbilidad.api.serializers.morbilidad_history_serializer import DetailMorbilidadHistorySerializer


class DetailMorbilidadViewSet(viewsets.ModelViewSet):
    serializer_class = DetailMorbilidadSerializer

    def get_queryset(self):
        include_inactive = self.request.query_params.get('include_inactive', 'false').lower() == 'true'
        manager = DetailMorbilidad.all_objects if include_inactive else DetailMorbilidad.objects
        queryset = manager.select_related(
            'patient',
            'patient__prefix',
            'morbilidad',
            'morbilidad__week',
            'morbilidad__month',
            'morbilidad__year',
            'morbilidad__status',
        ).all()

        fecha = self.request.query_params.get('fecha')
        fecha_desde = self.request.query_params.get('fecha_desde')
        fecha_hasta = self.request.query_params.get('fecha_hasta')
        week = self.request.query_params.get('week')
        month = self.request.query_params.get('month')
        year = self.request.query_params.get('year')
        morbilidad_id = self.request.query_params.get('morbilidad')
        cedula = self.request.query_params.get('cedula')

        if fecha:
            queryset = queryset.filter(fecha=fecha)
        if fecha_desde:
            queryset = queryset.filter(fecha__gte=fecha_desde)
        if fecha_hasta:
            queryset = queryset.filter(fecha__lte=fecha_hasta)
        if week:
            queryset = queryset.filter(morbilidad__week__number=week)
        if month:
            queryset = queryset.filter(morbilidad__month__number=month)
        if year:
            queryset = queryset.filter(morbilidad__year__number=year)
        if morbilidad_id:
            queryset = queryset.filter(morbilidad_id=morbilidad_id)
        if cedula:
            queryset = queryset.filter(patient__cedula__icontains=cedula.strip())

        return queryset

    @transaction.atomic
    def perform_create(self, serializer):
        reason = serializer.validated_data.get('reason', '')
        instance = serializer.save()
        AuditService.record(
            history_model=DetailMorbilidadHistory,
            fk_field='detail_morbilidad',
            instance=instance,
            action=AuditAction.CREATE,
            source=AuditSource.API,
            new_data=AuditService.extract_snapshot(instance, DetailMorbilidadHistory.TRACKED_FIELDS),
            changed_by=self.request.user,
            reason=reason or 'Registro manual de atención diaria desde API',
        )

    @transaction.atomic
    def perform_update(self, serializer):
        reason = serializer.validated_data.get('reason', '')
        previous_data = AuditService.extract_snapshot(
            serializer.instance,
            DetailMorbilidadHistory.TRACKED_FIELDS,
        )
        instance = serializer.save()
        new_data = AuditService.extract_snapshot(instance, DetailMorbilidadHistory.TRACKED_FIELDS)
        AuditService.record(
            history_model=DetailMorbilidadHistory,
            fk_field='detail_morbilidad',
            instance=instance,
            action=AuditAction.UPDATE,
            source=AuditSource.API,
            previous_data=previous_data,
            new_data=new_data,
            changed_by=self.request.user,
            reason=reason,
        )

    @transaction.atomic
    def perform_destroy(self, instance):
        reason = self.request.data.get('reason', '') if isinstance(self.request.data, dict) else ''
        previous_data = AuditService.extract_snapshot(
            instance,
            DetailMorbilidadHistory.TRACKED_FIELDS,
        )
        instance.delete()  # Soft delete (is_active = False)
        new_data = AuditService.extract_snapshot(instance, DetailMorbilidadHistory.TRACKED_FIELDS)
        AuditService.record(
            history_model=DetailMorbilidadHistory,
            fk_field='detail_morbilidad',
            instance=instance,
            action=AuditAction.SOFT_DELETE,
            source=AuditSource.API,
            previous_data=previous_data,
            new_data=new_data,
            changed_by=self.request.user,
            reason=reason or 'Desactivación lógica desde API',
        )

    @action(detail=True, methods=['post'], url_path='restore')
    @transaction.atomic
    def restore(self, request, pk=None):
        instance = get_object_or_404(DetailMorbilidad.all_objects, pk=pk)
        if instance.is_active:
            return Response(
                {'detail': 'El registro de atención ya se encuentra activo.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reason = request.data.get('reason', '') if isinstance(request.data, dict) else ''
        previous_data = AuditService.extract_snapshot(
            instance,
            DetailMorbilidadHistory.TRACKED_FIELDS,
        )
        instance.restore()
        new_data = AuditService.extract_snapshot(instance, DetailMorbilidadHistory.TRACKED_FIELDS)
        AuditService.record(
            history_model=DetailMorbilidadHistory,
            fk_field='detail_morbilidad',
            instance=instance,
            action=AuditAction.RESTORE,
            source=AuditSource.API,
            previous_data=previous_data,
            new_data=new_data,
            changed_by=request.user,
            reason=reason or 'Restauración desde API',
        )
        return Response(self.get_serializer(instance).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], url_path='history')
    def history(self, request, pk=None):
        instance = get_object_or_404(DetailMorbilidad.all_objects, pk=pk)
        queryset = instance.history.select_related('changed_by').all()
        serializer = DetailMorbilidadHistorySerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
