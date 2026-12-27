from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.core.models.base_history_model import AuditAction, AuditSource
from apps.core.services.audit_service import AuditService
from apps.patients.models.patient import Patient
from apps.patients.models.patient_history import PatientHistory
from apps.patients.api.serializers.patient_serializer import PatientSerializer
from apps.patients.api.serializers.patient_history_serializer import PatientHistorySerializer


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer

    def get_queryset(self):
        include_inactive = self.request.query_params.get('include_inactive', 'false').lower() == 'true'
        manager = Patient.all_objects if include_inactive else Patient.objects
        queryset = manager.select_related('prefix').all()

        cedula = self.request.query_params.get('cedula')
        prefix = self.request.query_params.get('prefix')
        search = self.request.query_params.get('search')

        if cedula:
            queryset = queryset.filter(cedula__icontains=cedula.strip())
        if prefix:
            queryset = queryset.filter(prefix__code__iexact=prefix.strip())
        if search:
            term = search.strip()
            queryset = queryset.filter(
                Q(cedula__icontains=term)
                | Q(nombre__icontains=term)
                | Q(apellido__icontains=term)
            )
        return queryset

    @transaction.atomic
    def perform_create(self, serializer):
        reason = serializer.validated_data.get('reason', '')
        instance = serializer.save()
        AuditService.record(
            history_model=PatientHistory,
            fk_field='patient',
            instance=instance,
            action=AuditAction.CREATE,
            source=AuditSource.API,
            new_data=AuditService.extract_snapshot(instance, PatientHistory.TRACKED_FIELDS),
            changed_by=self.request.user,
            reason=reason or 'Registro manual de paciente desde API',
        )

    @transaction.atomic
    def perform_update(self, serializer):
        reason = serializer.validated_data.get('reason', '')
        previous_data = AuditService.extract_snapshot(serializer.instance, PatientHistory.TRACKED_FIELDS)
        instance = serializer.save()
        new_data = AuditService.extract_snapshot(instance, PatientHistory.TRACKED_FIELDS)
        AuditService.record(
            history_model=PatientHistory,
            fk_field='patient',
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
        previous_data = AuditService.extract_snapshot(instance, PatientHistory.TRACKED_FIELDS)
        instance.delete()  # Soft delete (is_active = False)
        new_data = AuditService.extract_snapshot(instance, PatientHistory.TRACKED_FIELDS)
        AuditService.record(
            history_model=PatientHistory,
            fk_field='patient',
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
        instance = get_object_or_404(Patient.all_objects.select_related('prefix'), pk=pk)
        if instance.is_active:
            return Response(
                {'detail': 'El paciente ya se encuentra activo.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        reason = request.data.get('reason', '') if isinstance(request.data, dict) else ''
        previous_data = AuditService.extract_snapshot(instance, PatientHistory.TRACKED_FIELDS)
        instance.restore()
        new_data = AuditService.extract_snapshot(instance, PatientHistory.TRACKED_FIELDS)
        AuditService.record(
            history_model=PatientHistory,
            fk_field='patient',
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
        instance = get_object_or_404(Patient.all_objects, pk=pk)
        queryset = instance.history.select_related('changed_by').all()
        serializer = PatientHistorySerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
