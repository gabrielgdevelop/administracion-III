import pandas as pd
from django.db import transaction
from apps.catalogs.models.morbilidad_status import MorbilidadStatus
from apps.core.models.base_history_model import AuditAction, AuditSource
from apps.core.services.audit_service import AuditService
from apps.morbilidad.models.detail_morbilidad import DetailMorbilidad
from apps.morbilidad.models.detail_morbilidad_history import DetailMorbilidadHistory
from apps.morbilidad.models.morbilidad import Morbilidad
from apps.morbilidad.models.morbilidad_history import MorbilidadHistory
from apps.morbilidad.services.cedula_parser import CedulaParser
from apps.morbilidad.services.time_resolver import TimeCatalogResolver
from apps.patients.models.patient import Patient
from apps.patients.models.patient_history import PatientHistory


class ExcelMorbilidadService:
    EXPECTED_COLUMNS = ['Cedula', 'Nombre', 'Apellido', 'Fecha_Nacimiento', 'Diagnostico', 'Fecha']
    DEFAULT_STATUS_CODE = 'PEND'

    @classmethod
    def process_file(cls, file_path: str) -> int:
        df = pd.read_excel(file_path, dtype={'Cedula': str})
        df.columns = df.columns.str.strip()

        missing_cols = [col for col in cls.EXPECTED_COLUMNS if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Faltan las siguientes columnas: {', '.join(missing_cols)}.")

        df = df.dropna(how='all')
        if df.empty:
            raise ValueError("El archivo Excel no contiene registros de pacientes.")

        try:
            pending_status = MorbilidadStatus.objects.get(code=cls.DEFAULT_STATUS_CODE)
        except MorbilidadStatus.DoesNotExist:
            raise ValueError(
                "No existe el estado inicial 'Pendiente' (PEND) en BD. "
                "Ejecute 'python manage.py seed_catalogs'."
            )

        registros_creados = 0

        with transaction.atomic():
            for idx, row in df.iterrows():
                cls._insert_record(row, pending_status, row_number=idx + 2)
                registros_creados += 1

        return registros_creados

    @classmethod
    def _insert_record(cls, row, default_status: MorbilidadStatus, row_number: int):
        try:
            prefix_obj, cedula_num = CedulaParser.parse(row['Cedula'])
        except ValueError as exc:
            raise ValueError(f"Fila {row_number}: {exc}") from exc

        nombre = str(row['Nombre']).strip() if pd.notna(row['Nombre']) else ''
        apellido = str(row['Apellido']).strip() if pd.notna(row['Apellido']) else ''
        diagnostico = str(row['Diagnostico']).strip() if pd.notna(row['Diagnostico']) else ''

        if not nombre or not apellido or not diagnostico:
            raise ValueError(
                f"Fila {row_number}: Nombre, Apellido y Diagnostico son obligatorios."
            )

        if pd.isna(row['Fecha']):
            raise ValueError(f"Fila {row_number}: La Fecha de atención es obligatoria.")
        fecha_atencion = pd.to_datetime(row['Fecha']).date()

        fecha_nacimiento = None
        if pd.notna(row['Fecha_Nacimiento']) and str(row['Fecha_Nacimiento']).strip():
            fecha_nacimiento = pd.to_datetime(row['Fecha_Nacimiento']).date()

        patient_obj, created = Patient.all_objects.get_or_create(
            prefix=prefix_obj,
            cedula=cedula_num,
            defaults={
                'nombre': nombre,
                'apellido': apellido,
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
                source=AuditSource.TELEGRAM,
                new_data=AuditService.extract_snapshot(patient_obj, PatientHistory.TRACKED_FIELDS),
                reason='Registro inicial vía Excel de Telegram',
            )
        else:
            prev_snapshot = AuditService.extract_snapshot(patient_obj, PatientHistory.TRACKED_FIELDS)
            fields_to_update = []
            if not patient_obj.is_active:
                patient_obj.is_active = True
                fields_to_update.append('is_active')
            if fecha_nacimiento and not patient_obj.fecha_nacimiento:
                patient_obj.fecha_nacimiento = fecha_nacimiento
                fields_to_update.append('fecha_nacimiento')
            if fields_to_update:
                fields_to_update.append('updated_at')
                patient_obj.save(update_fields=fields_to_update)
                AuditService.record(
                    history_model=PatientHistory,
                    fk_field='patient',
                    instance=patient_obj,
                    action=AuditAction.UPDATE,
                    source=AuditSource.TELEGRAM,
                    previous_data=prev_snapshot,
                    new_data=AuditService.extract_snapshot(patient_obj, PatientHistory.TRACKED_FIELDS),
                    reason='Actualización automática de datos faltantes vía Excel de Telegram',
                )

        year_obj, month_obj, week_obj = TimeCatalogResolver.resolve_for_date(fecha_atencion)

        morbilidad_obj, morb_created = Morbilidad.objects.get_or_create(
            week=week_obj,
            defaults={
                'month': month_obj,
                'year': year_obj,
                'status': default_status,
            },
        )
        if morb_created:
            AuditService.record(
                history_model=MorbilidadHistory,
                fk_field='morbilidad',
                instance=morbilidad_obj,
                action=AuditAction.CREATE,
                source=AuditSource.TELEGRAM,
                new_data=AuditService.extract_snapshot(morbilidad_obj, MorbilidadHistory.TRACKED_FIELDS),
                reason='Apertura automática de morbilidad semanal vía Excel de Telegram',
            )

        detail_obj = DetailMorbilidad.objects.create(
            morbilidad=morbilidad_obj,
            patient=patient_obj,
            diagnostico=diagnostico,
            fecha=fecha_atencion,
        )
        AuditService.record(
            history_model=DetailMorbilidadHistory,
            fk_field='detail_morbilidad',
            instance=detail_obj,
            action=AuditAction.CREATE,
            source=AuditSource.TELEGRAM,
            new_data=AuditService.extract_snapshot(detail_obj, DetailMorbilidadHistory.TRACKED_FIELDS),
            reason='Registro diario vía Excel de Telegram',
        )
