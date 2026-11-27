"""Command-line interface for httpstatus."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .data import HEADER_REFERENCE, StatusInfo, get_header, get_status, list_statuses, search_statuses


def _format_status(s: StatusInfo) -> str:
    cache_txt = "yes" if s.cacheable_by_default else "no"
    return (
        f"{s.code} {s.phrase}  [{s.category}, {s.spec}]\n"
        f"  {s.summary}\n"
        f"  cacheable by default: {cache_txt}"
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="httpstatus",
        description="Offline HTTP status code and common header reference.",
    )
    parser.add_argument("--version", action="version", version=f"httpstatus {__version__}")
    parser.add_argument("--json", action="store_true", help="Output JSON")

    sub = parser.add_subparsers(dest="command", required=True)

    p_get = sub.add_parser("get", help="Look up one or more HTTP status codes")
    p_get.add_argument("codes", nargs="+", help="Numeric HTTP status codes (e.g. 200 429)")

    p_search = sub.add_parser("search", help="Search status codes by keyword")
    p_search.add_argument("query", help="Search keyword")

    p_list = sub.add_parser("list", help="List HTTP status codes")
    p_list.add_argument("--class", dest="category", choices=["1xx", "2xx", "3xx", "4xx", "5xx"], default=None)

    p_hdr = sub.add_parser("header", help="Look up common HTTP headers")
    p_hdr.add_argument("name", nargs="?", default=None, help="Header name (e.g. cache-control)")
    p_hdr.add_argument("--list", action="store_true", help="List all included headers")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "get":
        found: List[StatusInfo] = []
        missing: List[str] = []
        for raw in args.codes:
            if not raw.isdigit():
                missing.append(raw)
                continue
            info = get_status(int(raw))
            if info is None:
                missing.append(raw)
            else:
                found.append(info)
        if args.json:
            payload = [s.to_dict() for s in found]
            print(json.dumps(payload[0] if len(payload) == 1 and not missing else {"found": payload, "unknown": missing}, indent=2))
        else:
            for s in found:
                print(_format_status(s))
            for m in missing:
                print(f"unknown status code: {m}", file=sys.stderr)
        return 0 if not missing else 1

    if args.command == "search":
        hits = search_statuses(args.query)
        if args.json:
            print(json.dumps([s.to_dict() for s in hits], indent=2))
        else:
            if not hits:
                print(f"No status codes matching '{args.query}'", file=sys.stderr)
                return 1
            for s in hits:
                print(f"{s.code} {s.phrase:32s} {s.summary}")
        return 0 if hits else 1

    if args.command == "list":
        items = list_statuses(args.category)
        if args.json:
            print(json.dumps([s.to_dict() for s in items], indent=2))
        else:
            for s in items:
                print(f"{s.code} {s.phrase:32s} [{s.spec}]")
        return 0

    if args.command == "header":
        if args.list or not args.name:
            items = sorted(HEADER_REFERENCE.values(), key=lambda h: h.name)
            if args.json:
                print(json.dumps([h.to_dict() for h in items], indent=2))
            else:
                for h in items:
                    print(f"{h.name:28s} ({h.direction})  {h.summary}")
            return 0
        hdr = get_header(args.name)
        if hdr is None:
            print(f"unknown header: {args.name}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(hdr.to_dict(), indent=2))
        else:
            print(f"{hdr.name}  [{hdr.direction}, {hdr.spec}]")
            print(f"  {hdr.summary}")
            print(f"  example: {hdr.example}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
