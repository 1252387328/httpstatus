"""Offline HTTP status code and header reference."""

from .data import (
    HEADER_REFERENCE,
    STATUS_CODES,
    HeaderInfo,
    StatusInfo,
    get_header,
    get_status,
    list_statuses,
    search_statuses,
)

__all__ = [
    "HEADER_REFERENCE",
    "STATUS_CODES",
    "HeaderInfo",
    "StatusInfo",
    "get_header",
    "get_status",
    "list_statuses",
    "search_statuses",
]
__version__ = "0.1.0"
