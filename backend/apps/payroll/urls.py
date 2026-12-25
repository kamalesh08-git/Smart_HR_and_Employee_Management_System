"""URL routing for payroll, salary structures, and payslips."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.payroll.views import (
    GeneratePayrollView,
    MyPayslipsView,
    MySalaryView,
    PayrollRecordViewSet,
    PayslipPDFDownloadView,
    SalaryStructureViewSet,
)

router = DefaultRouter()
router.register("payroll/salary-structures", SalaryStructureViewSet, basename="salary-structure")
router.register("payroll/records", PayrollRecordViewSet, basename="payroll-record")

urlpatterns = [
    path("payroll/generate/", GeneratePayrollView.as_view(), name="payroll-generate"),
    path("payroll/my-salary/", MySalaryView.as_view(), name="my-salary"),
    path("payroll/my-payslips/", MyPayslipsView.as_view(), name="my-payslips"),
    path("payroll/my-payslips/<int:pk>/pdf/", PayslipPDFDownloadView.as_view(), name="my-payslip-pdf"),
    path("payroll/records/<int:pk>/pdf/", PayslipPDFDownloadView.as_view(), name="payroll-record-pdf"),
    path("", include(router.urls)),
]
