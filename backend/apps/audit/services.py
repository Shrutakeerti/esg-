from apps.audit.models import AuditLog


class AuditService:
    @staticmethod
    def log(
        *,
        action: str,
        entity_type: str,
        entity_id: str,
        tenant,
        user=None,
        before_state=None,
        after_state=None,
        reason: str = "",
    ) -> AuditLog:
        return AuditLog.objects.create(
            tenant=tenant,
            action=action,
            user=user,
            entity_type=entity_type,
            entity_id=entity_id,
            before_state=before_state,
            after_state=after_state,
            reason=reason,
        )
