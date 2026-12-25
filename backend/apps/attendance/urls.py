"""URL routing for attendance management."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.attendance.views import (
    AttendanceManagementViewSet,
    AttendanceSummaryView,
    CheckInView,
    CheckOutView,
    MyAttendanceViewSet,
)

router = DefaultRouter()
router.register("attendance/my-records", MyAttendanceViewSet, basename="my-attendance")
router.register("attendance", AttendanceManagementViewSet, basename="attendance")

urlpatterns = [
    path("attendance/check-in/", CheckInView.as_view(), name="attendance-check-in"),
    path("attendance/check-out/", CheckOutView.as_view(), name="attendance-check-out"),
    path("attendance/summary/", AttendanceSummaryView.as_view(), name="attendance-summary"),
    path("", include(router.urls)),
]
