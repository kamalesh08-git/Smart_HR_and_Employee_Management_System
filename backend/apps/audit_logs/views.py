"""Administrator-only audit log viewing endpoint."""

from rest_framework import generics

from apps.audit_logs.models import AuditLog
from apps.audit_logs.serializers import AuditLogSerializer
from apps.core.permissions import IsAdmin


class AuditLogListView(generics.ListAPIView):
    """List immutable audit log records (Administrator only)."""

    permission_classes = (IsAdmin,)
    serializer_class = AuditLogSerializer

    def get_queryset(self):
        qs = AuditLog.objects.select_related("actor").all()
        params = self.request.query_params
        if params.get("action"):
            qs = qs.filter(action__iexact=params["action"].strip())
        if params.get("entity_type"):
            qs = qs.filter(entity_type__iexact=params["entity_type"].strip())
        if params.get("actor"):
            qs = qs.filter(actor_id=params["actor"])
        return qs
