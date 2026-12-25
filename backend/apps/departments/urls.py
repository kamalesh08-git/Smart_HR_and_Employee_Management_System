"""URL routing for departments and designations."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.departments.views import DepartmentViewSet, DesignationViewSet

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")
router.register("designations", DesignationViewSet, basename="designation")

urlpatterns = [
    path("", include(router.urls)),
]
