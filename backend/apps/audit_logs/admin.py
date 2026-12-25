"""Admin registration for audit logs."""

from django.contrib import admin

from apps.audit_logs.models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("actor", "action", "entity_type", "entity_id", "ip_address", "created_at")
    list_filter = ("action", "entity_type")
    readonly_fields = ("actor", "action", "entity_type", "entity_id", "changes", "ip_address", "user_agent", "created_at")
