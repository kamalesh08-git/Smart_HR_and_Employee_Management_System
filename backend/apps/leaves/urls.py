"""URL routing for Leave Management."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.leaves.views import (
    LeaveBalanceViewSet,
    LeaveRequestViewSet,
    LeaveSummaryView,
    LeaveTypeViewSet,
    MyLeaveBalanceView,
)

router = DefaultRouter()
router.register("leaves/types", LeaveTypeViewSet, basename="leave-type")
router.register("leaves/balances", LeaveBalanceViewSet, basename="leave-balance")
router.register("leaves/requests", LeaveRequestViewSet, basename="leave-request")

urlpatterns = [
    path("leaves/balances/me/", MyLeaveBalanceView.as_view(), name="my-leave-balances"),
    path("leaves/summary/", LeaveSummaryView.as_view(), name="leave-summary"),
    path("", include(router.urls)),
]
