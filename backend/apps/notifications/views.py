"""Views for listing and marking user notifications as read."""

from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.notifications.models import Notification
from apps.notifications.serializers import NotificationSerializer


class NotificationListView(generics.ListAPIView):
    """List notifications belonging exclusively to the authenticated user."""

    permission_classes = (IsAuthenticated,)
    serializer_class = NotificationSerializer

    def get_queryset(self):
        qs = Notification.objects.filter(recipient=self.request.user)
        is_read = self.request.query_params.get("is_read")
        if is_read is not None:
            qs = qs.filter(is_read=is_read.lower() in ("true", "1"))
        return qs


class UnreadNotificationCountView(APIView):
    """Return the unread notification count for the authenticated user."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Get unread notification count", responses={200: OpenApiTypes.OBJECT}, tags=["Notifications"])
    def get(self, request, *args, **kwargs) -> Response:
        count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        return Response({"unread_count": count}, status=status.HTTP_200_OK)


class MarkNotificationReadView(APIView):
    """Mark a single user-owned notification as read."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Mark a notification as read", request=None, responses={200: NotificationSerializer}, tags=["Notifications"])
    def patch(self, request, pk: int, *args, **kwargs) -> Response:
        notification = Notification.objects.filter(pk=pk, recipient=request.user).first()
        if not notification:
            return Response(
                {"success": False, "error": {"code": "not_found", "message": "Notification not found.", "details": None}},
                status=status.HTTP_404_NOT_FOUND,
            )
        if not notification.is_read:
            notification.is_read = True
            notification.read_at = timezone.now()
            notification.save(update_fields=["is_read", "read_at", "updated_at"])
        return Response(NotificationSerializer(notification).data, status=status.HTTP_200_OK)

    @extend_schema(summary="Mark a notification as read", request=None, responses={200: NotificationSerializer}, tags=["Notifications"])
    def post(self, request, pk: int, *args, **kwargs) -> Response:
        return self.patch(request, pk, *args, **kwargs)


class MarkAllNotificationsReadView(APIView):
    """Mark all unread notifications for the authenticated user as read."""

    permission_classes = (IsAuthenticated,)

    @extend_schema(summary="Mark all notifications as read", request=None, responses={200: OpenApiTypes.OBJECT}, tags=["Notifications"])
    def post(self, request, *args, **kwargs) -> Response:
        updated = Notification.objects.filter(recipient=request.user, is_read=False).update(
            is_read=True,
            read_at=timezone.now(),
        )
        return Response({"marked_read": updated}, status=status.HTTP_200_OK)
