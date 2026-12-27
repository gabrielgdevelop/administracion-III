from datetime import date, datetime
from apps.core.models.base_history_model import AuditAction, AuditSource


class AuditService:
    """
    Servicio centralizado de auditoría forense.
    Calcula diferencias exactas entre previous_data y new_data y persiste
    registros inmutables dentro de la misma transacción de negocio.
    """

    @staticmethod
    def _serialize_value(value):
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        return value

    @classmethod
    def extract_snapshot(cls, instance, fields: list[str]) -> dict:
        snapshot = {}
        for field in fields:
            raw_val = getattr(instance, field)
            snapshot[field] = cls._serialize_value(raw_val)
        return snapshot

    @classmethod
    def compute_changed_fields(cls, previous_data: dict | None, new_data: dict | None) -> list[str]:
        if not previous_data or not new_data:
            return []
        all_keys = set(previous_data.keys()) | set(new_data.keys())
        return sorted(key for key in all_keys if previous_data.get(key) != new_data.get(key))

    @classmethod
    def record(
        cls,
        *,
        history_model,
        fk_field: str,
        instance,
        action: str,
        source: str = AuditSource.API,
        previous_data: dict | None = None,
        new_data: dict | None = None,
        changed_by=None,
        reason: str = '',
    ):
        user = changed_by if (changed_by and getattr(changed_by, 'is_authenticated', False)) else None
        changed_fields = (
            cls.compute_changed_fields(previous_data, new_data)
            if action == AuditAction.UPDATE
            else []
        )
        return history_model.objects.create(
            **{fk_field: instance},
            action=action,
            source=source,
            changed_by=user,
            previous_data=previous_data,
            new_data=new_data,
            changed_fields=changed_fields,
            reason=reason or '',
        )
