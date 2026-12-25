"""Shared pagination classes for consistent API list responses."""

from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """Standard page-number pagination supporting client-configurable page_size."""

    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
