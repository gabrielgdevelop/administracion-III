from rest_framework import serializers
from apps.catalogs.models.morbilidad_status import MorbilidadStatus
from apps.core.models.base_history_model import AuditAction, AuditSource
from apps.core.services.audit_service import AuditService
from apps.morbilidad.models.detail_morbilidad import DetailMorbilidad
from apps.morbilidad.models.morbilidad import Morbilidad
from apps.morbilidad.models.morbilidad_history import MorbilidadHistory
from apps.morbilidad.services.cedula_parser import CedulaParser
from apps.morbilidad.services.time_resolver import TimeCatalogResolver
from apps.patients.api.serializers.patient_serializer import PatientSerializer
from apps.patients.models.patient import Patient
from apps.patients.models.patient_history import PatientHistory


class DetailMorbilidadSerializer(serializers.ModelSerializer):
    patient_detail = PatientSerializer(source='patient', read_only=True)
    week_number = serializers.IntegerField(source='morbilidad.week.number', read_only=True)
    month_name = serializers.CharField(source='morbilidad.month.name', read_only=True)
    year_number = serializers.IntegerField(source='morbilidad.year.number', read_only=True)
    status_code = serializers.CharField(source='morbilidad.status.code', read_only=True)
    status_name = serializers.CharField(source='morbilidad.status.name', read_only=True)

    # Campos opcionales para alta rápida de paciente si no se pasa patient (ID)
    patient = serializers.PrimaryKeyRelatedField(
        queryset=Patient.objects.all(),
        required=False,
        allow_null=True,
    )
    documento = serializers.CharField(write_only=True, required=False, allow_blank=False)
    nombre = serializers.CharField(write_only=True, required=False, allow_blank=False)
    apellido = serializers.CharField(write_only=True, required=False, allow_blank=False)
    fecha_nacimiento = serializers.DateField(write_only=True, required=False, allow_null=True)
    reason = serializers.CharField(write_only=True, required=False, allow_blank=True, default='')

    class Meta:
        model = DetailMorbilidad
        fields = [
            'id',
            'morbilidad',
            'week_number',
            'month_name',
            'year_number',
            'status_code',
            'status_name',
            'patient',
            'patient_detail',
            'documento',
            'nombre',
            'apellido',
            'fecha_nacimiento',
            'diagnostico',
            'fecha',
            'is_active',
            'created_at',
            'updated_at',
            'reason',
        ]
        read_only_fields = ['id', 'morbilidad', 'is_active', 'created_at', 'updated_at']

    def validate(self, attrs):
        is_create = self.instance is None
        patient = attrs.get('patient')
        documento = attrs.get('documento')

        if is_create and not patient and not documento:
            raise serializers.ValidationError(
                'Debe enviar un ID de paciente existente (patient) o un documento ([prefijo][cedula]).'
            )

        if documento:
            try:
                prefix_obj, cedula_num = CedulaParser.parse(documento)
            except ValueError as exc:
                raise serializers.ValidationError({'documento': str(exc)}) from exc
            attrs['_parsed_prefix'] = prefix_obj
            attrs['_parsed_cedula'] = cedula_num

            existing = Patient.all_objects.filter(prefix=prefix_obj, cedula=cedula_num).first()
            if not existing and (not attrs.get('nombre') or not attrs.get('apellido')):
                raise serializers.ValidationError(
                    'El paciente no existe en BD; debe proporcionar nombre y apellido para crearlo.'
                )

        return attrs

    def _resolve_morbilidad_for_date(self, fecha, user):
        year_obj, month_obj, week_obj = TimeCatalogResolver.resolve_for_date(fecha)
        try:
            pending_status = MorbilidadStatus.objects.get(code='PEND')
        except MorbilidadStatus.DoesNotExist as exc:
            raise serializers.ValidationError(
                "No existe el estado inicial 'PEND'. Ejecute 'python manage.py seed_catalogs'."
            ) from exc

        morbilidad_obj, created = Morbilidad.objects.get_or_create(
            week=week_obj,
            defaults={
                'month': month_obj,
                'year': year_obj,
                'status': pending_status,
            },
        )
        if created:
            AuditService.record(
                history_model=MorbilidadHistory,
                fk_field='morbilidad',
                instance=morbilidad_obj,
                action=AuditAction.CREATE,
                source=AuditSource.API,
                new_data=AuditService.extract_snapshot(morbilidad_obj, MorbilidadHistory.TRACKED_FIELDS),
                changed_by=user,
                reason='Apertura automática de morbilidad semanal desde API',
            )
        return morbilidad_obj

    def _resolve_patient(self, validated_data, user):
        patient = validated_data.pop('patient', None)
        validated_data.pop('documento', None)
        nombre = validated_data.pop('nombre', None)
        apellido = validated_data.pop('apellido', None)
        fecha_nacimiento = validated_data.pop('fecha_nacimiento', None)
        prefix_obj = validated_data.pop('_parsed_prefix', None)
        cedula_num = validated_data.pop('_parsed_cedula', None)

        if patient:
            return patient

        patient_obj, created = Patient.all_objects.get_or_create(
            prefix=prefix_obj,
            cedula=cedula_num,
            defaults={
                'nombre': nombre.strip(),
                'apellido': apellido.strip(),
                'fecha_nacimiento': fecha_nacimiento,
                'is_active': True,
            },
        )
        if created:
            AuditService.record(
                history_model=PatientHistory,
                fk_field='patient',
                instance=patient_obj,
                action=AuditAction.CREATE,
                source=AuditSource.API,
                new_data=AuditService.extract_snapshot(patient_obj, PatientHistory.TRACKED_FIELDS),
                changed_by=user,
                reason='Registro manual de paciente desde registro de morbilidad',
            )
        elif not patient_obj.is_active:
            prev = AuditService.extract_snapshot(patient_obj, PatientHistory.TRACKED_FIELDS)
            patient_obj.restore()
            AuditService.record(
                history_model=PatientHistory,
                fk_field='patient',
                instance=patient_obj,
                action=AuditAction.RESTORE,
                source=AuditSource.API,
                previous_data=prev,
                new_data=AuditService.extract_snapshot(patient_obj, PatientHistory.TRACKED_FIELDS),
                changed_by=user,
                reason='Reactivación automática al registrar morbilidad',
            )
        return patient_obj

    def create(self, validated_data):
        validated_data.pop('reason', None)
        request = self.context.get('request')
        user = request.user if request else None

        patient_obj = self._resolve_patient(validated_data, user)
        morbilidad_obj = self._resolve_morbilidad_for_date(validated_data['fecha'], user)

        return DetailMorbilidad.objects.create(
            morbilidad=morbilidad_obj,
            patient=patient_obj,
            diagnostico=validated_data['diagnostico'],
            fecha=validated_data['fecha'],
        )

    def update(self, instance, validated_data):
        validated_data.pop('reason', None)
        validated_data.pop('documento', None)
        validated_data.pop('nombre', None)
        validated_data.pop('apellido', None)
        validated_data.pop('fecha_nacimiento', None)
        validated_data.pop('_parsed_prefix', None)
        validated_data.pop('_parsed_cedula', None)

        request = self.context.get('request')
        user = request.user if request else None

        new_fecha = validated_data.get('fecha')
        if new_fecha and new_fecha != instance.fecha:
            instance.morbilidad = self._resolve_morbilidad_for_date(new_fecha, user)

        if 'patient' in validated_data and validated_data['patient'] is not None:
            instance.patient = validated_data['patient']
        if 'diagnostico' in validated_data:
            instance.diagnostico = validated_data['diagnostico']
        if new_fecha:
            instance.fecha = new_fecha

        instance.save()
        return instance
