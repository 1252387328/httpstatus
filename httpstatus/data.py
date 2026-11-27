"""Curated offline database of HTTP status codes and common headers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class StatusInfo:
    code: int
    phrase: str
    category: str
    spec: str
    cacheable_by_default: bool
    summary: str

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "phrase": self.phrase,
            "category": self.category,
            "spec": self.spec,
            "cacheable_by_default": self.cacheable_by_default,
            "summary": self.summary,
        }


@dataclass(frozen=True)
class HeaderInfo:
    name: str
    direction: str
    spec: str
    summary: str
    example: str

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "direction": self.direction,
            "spec": self.spec,
            "summary": self.summary,
            "example": self.example,
        }


_RAW_STATUSES = [
    # 1xx Informational
    (100, "Continue", "1xx", "RFC 9110", False, "Initial request headers received; client may proceed with sending the body."),
    (101, "Switching Protocols", "1xx", "RFC 9110", False, "Server agrees to switch to the protocol requested in the Upgrade header."),
    (102, "Processing", "1xx", "RFC 2518", False, "WebDAV: server accepted the request and is still processing it."),
    (103, "Early Hints", "1xx", "RFC 8297", False, "Preliminary headers (such as Link preload hints) sent before the final response."),
    # 2xx Successful
    (200, "OK", "2xx", "RFC 9110", True, "Request succeeded."),
    (201, "Created", "2xx", "RFC 9110", False, "Request succeeded and one or more new resources were created."),
    (202, "Accepted", "2xx", "RFC 9110", False, "Request accepted for asynchronous processing; outcome is not yet known."),
    (203, "Non-Authoritative Information", "2xx", "RFC 9110", True, "Response metadata was modified by a transforming proxy."),
    (204, "No Content", "2xx", "RFC 9110", True, "Request succeeded and there is no response body to return."),
    (205, "Reset Content", "2xx", "RFC 9110", False, "Request succeeded; client should reset the document view."),
    (206, "Partial Content", "2xx", "RFC 9110", True, "Server delivered only the requested byte range(s)."),
    (207, "Multi-Status", "2xx", "RFC 4918", False, "WebDAV: response body contains status information for multiple resources."),
    (208, "Already Reported", "2xx", "RFC 5842", False, "WebDAV: members of a binding were already enumerated earlier in the response."),
    (226, "IM Used", "2xx", "RFC 3229", False, "Response represents the result of instance-manipulations applied to the resource."),
    # 3xx Redirection
    (300, "Multiple Choices", "3xx", "RFC 9110", True, "Target resource has multiple representations; client or user should select one."),
    (301, "Moved Permanently", "3xx", "RFC 9110", True, "Resource moved permanently to the Location URI; clients may change POST to GET."),
    (302, "Found", "3xx", "RFC 9110", False, "Resource resides temporarily at the Location URI; clients historically switch POST to GET."),
    (303, "See Other", "3xx", "RFC 9110", False, "Redirect to another URI using GET (common after POST form submission)."),
    (304, "Not Modified", "3xx", "RFC 9110", True, "Conditional GET/HEAD matched; cached representation is still valid."),
    (307, "Temporary Redirect", "3xx", "RFC 9110", False, "Temporary redirect that strictly preserves the original HTTP method and body."),
    (308, "Permanent Redirect", "3xx", "RFC 9110", True, "Permanent redirect that strictly preserves the original HTTP method and body."),
    # 4xx Client Error
    (400, "Bad Request", "4xx", "RFC 9110", False, "Server could not understand the request due to malformed syntax or invalid framing."),
    (401, "Unauthorized", "4xx", "RFC 9110", False, "Valid authentication credentials are required (see WWW-Authenticate header)."),
    (402, "Payment Required", "4xx", "RFC 9110", False, "Reserved for future payment schemes; used by some APIs for billing limits."),
    (403, "Forbidden", "4xx", "RFC 9110", False, "Server understood the request but refuses to authorize it."),
    (404, "Not Found", "4xx", "RFC 9110", True, "No current representation found for the target resource."),
    (405, "Method Not Allowed", "4xx", "RFC 9110", True, "HTTP method is not supported for this resource (see Allow header)."),
    (406, "Not Acceptable", "4xx", "RFC 9110", False, "No representation matches the client's Accept-* negotiation headers."),
    (407, "Proxy Authentication Required", "4xx", "RFC 9110", False, "Client must authenticate with the proxy (see Proxy-Authenticate header)."),
    (408, "Request Timeout", "4xx", "RFC 9110", False, "Server did not receive a complete request within its wait window."),
    (409, "Conflict", "4xx", "RFC 9110", False, "Request conflicts with the current state of the target resource."),
    (410, "Gone", "4xx", "RFC 9110", True, "Resource is no longer available and is not expected to return."),
    (411, "Length Required", "4xx", "RFC 9110", False, "Server requires a valid Content-Length header."),
    (412, "Precondition Failed", "4xx", "RFC 9110", False, "One or more conditional headers (If-Match, If-Unmodified-Since) evaluated false."),
    (413, "Content Too Large", "4xx", "RFC 9110", False, "Request payload exceeds the server's configured size limit."),
    (414, "URI Too Long", "4xx", "RFC 9110", True, "Request target URI is longer than the server is willing to interpret."),
    (415, "Unsupported Media Type", "4xx", "RFC 9110", False, "Request Content-Type or Content-Encoding is not supported."),
    (416, "Range Not Satisfiable", "4xx", "RFC 9110", False, "None of the requested byte ranges overlap the resource's current extent."),
    (417, "Expectation Failed", "4xx", "RFC 9110", False, "Server cannot meet the expectation given in the Expect header."),
    (418, "I'm a teapot", "4xx", "RFC 2324 / 9110", False, "Unused/Easter-egg status code reserved from HTCPCP."),
    (421, "Misdirected Request", "4xx", "RFC 9110", False, "Request directed at a server unable to produce a response for the scheme/authority."),
    (422, "Unprocessable Content", "4xx", "RFC 9110", False, "Request syntax is valid but semantic validation of the payload failed."),
    (423, "Locked", "4xx", "RFC 4918", False, "WebDAV: target resource is locked."),
    (424, "Failed Dependency", "4xx", "RFC 4918", False, "WebDAV: request failed because a prior dependent action failed."),
    (425, "Too Early", "4xx", "RFC 8470", False, "Server declines to process TLS early data due to replay risk."),
    (426, "Upgrade Required", "4xx", "RFC 9110", False, "Client must switch to a different protocol listed in the Upgrade header."),
    (428, "Precondition Required", "4xx", "RFC 6585", False, "Origin server requires the request to be conditional to prevent lost updates."),
    (429, "Too Many Requests", "4xx", "RFC 6585", False, "Client exceeded rate limits (check Retry-After header)."),
    (431, "Request Header Fields Too Large", "4xx", "RFC 6585", False, "One or more header fields, or all headers combined, exceed server limits."),
    (451, "Unavailable For Legal Reasons", "4xx", "RFC 7725", True, "Access denied due to a legal demand or censorship order."),
    # 5xx Server Error
    (500, "Internal Server Error", "5xx", "RFC 9110", False, "Server encountered an unexpected condition preventing fulfillment."),
    (501, "Not Implemented", "5xx", "RFC 9110", True, "Server does not support the functionality required to fulfill the request."),
    (502, "Bad Gateway", "5xx", "RFC 9110", False, "Gateway or proxy received an invalid response from an upstream server."),
    (503, "Service Unavailable", "5xx", "RFC 9110", False, "Server is temporarily overloaded or down for maintenance (check Retry-After)."),
    (504, "Gateway Timeout", "5xx", "RFC 9110", False, "Gateway or proxy did not receive a timely response from an upstream server."),
    (505, "HTTP Version Not Supported", "5xx", "RFC 9110", False, "Server does not support the major HTTP version used in the request."),
    (506, "Variant Also Negotiates", "5xx", "RFC 2295", False, "Server configuration error caused circular content negotiation."),
    (507, "Insufficient Storage", "5xx", "RFC 4918", False, "WebDAV: server cannot store the representation needed to complete the request."),
    (508, "Loop Detected", "5xx", "RFC 5842", False, "WebDAV: server detected an infinite loop while processing the request."),
    (510, "Not Extended", "5xx", "RFC 2774", False, "Further extensions to the request are required for the server to fulfill it."),
    (511, "Network Authentication Required", "5xx", "RFC 6585", False, "Client must authenticate to gain network access (e.g. captive portal)."),
]

STATUS_CODES: Dict[int, StatusInfo] = {
    code: StatusInfo(code, phrase, cat, spec, cacheable, summary)
    for code, phrase, cat, spec, cacheable, summary in _RAW_STATUSES
}

_RAW_HEADERS = [
    ("Authorization", "request", "RFC 9110", "Credentials to authenticate the client to the origin server.", "Authorization: Bearer <token>"),
    ("Cache-Control", "request/response", "RFC 9111", "Directives controlling caching behavior in browsers and shared proxies.", "Cache-Control: public, max-age=3600"),
    ("Content-Type", "request/response", "RFC 9110", "Media type and optional charset/boundary of the message body.", "Content-Type: application/json; charset=utf-8"),
    ("ETag", "response", "RFC 9110", "Opaque validator identifying a specific version of a resource.", 'ETag: "67ab43-1024"'),
    ("If-None-Match", "request", "RFC 9110", "Conditional request header triggering 304 Not Modified when ETag matches.", 'If-None-Match: "67ab43-1024"'),
    ("Location", "response", "RFC 9110", "Target URL for 3xx redirects or the URI of a newly created 201 resource.", "Location: https://example.com/items/42"),
    ("Retry-After", "response", "RFC 9110", "Delay in seconds or HTTP-date indicating when to retry (429 / 503).", "Retry-After: 120"),
    ("Strict-Transport-Security", "response", "RFC 6797", "Instructs browsers to access the host exclusively over HTTPS.", "Strict-Transport-Security: max-age=31536000; includeSubDomains"),
    ("Vary", "response", "RFC 9110", "Lists request headers that determine which cached response variant applies.", "Vary: Accept-Encoding, Origin"),
    ("WWW-Authenticate", "response", "RFC 9110", "Authentication scheme and parameters returned with 401 Unauthorized.", 'WWW-Authenticate: Bearer realm="api"'),
]

HEADER_REFERENCE: Dict[str, HeaderInfo] = {
    name.lower(): HeaderInfo(name, direction, spec, summary, example)
    for name, direction, spec, summary, example in _RAW_HEADERS
}


def get_status(code: int) -> Optional[StatusInfo]:
    return STATUS_CODES.get(code)


def list_statuses(category: Optional[str] = None) -> List[StatusInfo]:
    items = sorted(STATUS_CODES.values(), key=lambda s: s.code)
    if category:
        cat = category.lower()
        items = [s for s in items if s.category == cat]
    return items


def search_statuses(query: str) -> List[StatusInfo]:
    q = query.strip().lower()
    if not q:
        return []
    return [
        s
        for s in sorted(STATUS_CODES.values(), key=lambda x: x.code)
        if q in str(s.code) or q in s.phrase.lower() or q in s.summary.lower() or q in s.spec.lower()
    ]


def get_header(name: str) -> Optional[HeaderInfo]:
    return HEADER_REFERENCE.get(name.strip().lower())
