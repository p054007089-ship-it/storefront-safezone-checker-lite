#!/usr/bin/env python3
"""Storefront Safe-Zone Checker Lite (MIT) - pure stdlib cover validator & WCAG contrast checker.

  cover_lite.py check-safezone INPUT.png [--width 630 --height 500 --badge-w 90 --badge-h 48 --max-kb 3072]
  cover_lite.py contrast       #FFFFFF #0B0F17

Exit codes: 0 ok, 1 validation / contrast fail, 2 usage / input error. Supports 8-bit non-interlaced PNG.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import cover_verify as ver  # noqa: E402


def cmd_check(a):
    res = ver.audit_cover_file(a.input, a.width, a.height, a.badge_w, a.badge_h, a.max_kb)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


def cmd_contrast(a):
    fg = ver.parse_hex_rgb(a.fg)
    bg = ver.parse_hex_rgb(a.bg)
    ratio = ver.contrast_ratio(fg, bg)
    grade = ver.wcag_grade(ratio)
    print("contrast %s on %s = %.2f:1 (%s)" % (a.fg, a.bg, ratio, grade))
    return 0 if grade != "FAIL" else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check-safezone")
    p.add_argument("input")
    p.add_argument("--width", type=int, default=630)
    p.add_argument("--height", type=int, default=500)
    p.add_argument("--badge-w", type=int, default=90)
    p.add_argument("--badge-h", type=int, default=48)
    p.add_argument("--max-kb", type=int, default=3072)
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("contrast")
    p.add_argument("fg")
    p.add_argument("bg")
    p.set_defaults(fn=cmd_contrast)

    a = ap.parse_args(argv)
    try:
        return a.fn(a)
    except (FileNotFoundError, ValueError) as exc:
        print("ERROR " + str(exc))
        return 2


if __name__ == "__main__":
    sys.exit(main())
