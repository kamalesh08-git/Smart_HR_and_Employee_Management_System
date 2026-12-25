"""URL routing for dashboard analytics and CSV reports."""

from django.urls import path

from apps.analytics.views import (
    AttendanceCSVExportView,
    DashboardAnalyticsView,
    DepartmentCSVExportView,
    EmployeeCSVExportView,
    LeaveCSVExportView,
    PayrollCSVExportView,
)

urlpatterns = [
    path("analytics/dashboard/", DashboardAnalyticsView.as_view(), name="analytics-dashboard"),
    path("reports/employees/csv/", EmployeeCSVExportView.as_view(), name="report-employees-csv"),
    path("reports/attendance/csv/", AttendanceCSVExportView.as_view(), name="report-attendance-csv"),
    path("reports/leaves/csv/", LeaveCSVExportView.as_view(), name="report-leaves-csv"),
    path("reports/payroll/csv/", PayrollCSVExportView.as_view(), name="report-payroll-csv"),
    path("reports/departments/csv/", DepartmentCSVExportView.as_view(), name="report-departments-csv"),
]
