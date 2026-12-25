"""Safe audit logging helper stripping sensitive keys."""

from apps.audit_logs.models import AuditLog
from apps.core.utils import get_client_ip

SENSITIVE_KEYS = {
    "password",
    "new_password",
    "current_password",
    "confirm_password",
    "access",
    "refresh",
    "token",
    "secret",
    "secret_key",
    "authorization",
}


def _sanitize_changes(data: dict | None) -> dict:
    if not isinstance(data, dict):
        return {}
    sanitized = {}
    for key, val in data.items():
        if str(key).lower() in SENSITIVE_KEYS:
            sanitized[key] = "[REDACTED]"
        elif isinstance(val, dict):
            sanitized[key] = _sanitize_changes(val)
        else:
            sanitized[key] = val
    return sanitized


def record_audit_log(
    *,
    actor=None,
    action: str,
    entity_type: str,
    entity_id: object = "",
    changes: dict | None = None,
    request=None,
) -> AuditLog:
    """Persist an audit log record with sensitive fields redacted."""
    user_agent = ""
    if request is not None:
        user_agent = request.META.get("HTTP_USER_AGENT", "")[:500]
    return AuditLog.objects.create(
        actor=actor if getattr(actor, "is_authenticated", False) else None,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else "",
        changes=_sanitize_changes(changes),
        ip_address=get_client_ip(request),
        user_agent=user_agent,
    )
