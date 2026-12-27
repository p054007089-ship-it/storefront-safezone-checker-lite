#!/usr/bin/env python3
"""Storefront cover safe-zone & WCAG 2.1 contrast checker (Python 3.9+ stdlib only). Shared by Lite and Pro."""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import png_io  # noqa: E402


def _channel_lin(c: int) -> float:
    s = c / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb) -> float:
    return 0.2126 * _channel_lin(rgb[0]) + 0.7152 * _channel_lin(rgb[1]) + 0.0722 * _channel_lin(rgb[2])


def contrast_ratio(rgb_a, rgb_b) -> float:
    la = relative_luminance(rgb_a)
    lb = relative_luminance(rgb_b)
    hi, lo = max(la, lb), min(la, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def wcag_grade(ratio: float) -> str:
    if ratio >= 7.0:
        return "AAA"
    if ratio >= 4.5:
        return "AA"
    if ratio >= 3.0:
        return "AA-Large"
    return "FAIL"


def parse_hex_rgb(text: str):
    h = text.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        raise ValueError("expected hex color like #ff7a2f")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _luma(r: int, g: int, b: int) -> float:
    return 0.299 * r + 0.587 * g + 0.114 * b


def check_region_clutter(w: int, h: int, rows, rx: int, ry: int, rw: int, rh: int) -> dict:
    """Measure luminance variance + adjacent-pixel edge density inside a badge safe-zone rectangle."""
    x0, y0 = max(0, rx), max(0, ry)
    x1, y1 = min(w, rx + rw), min(h, ry + rh)
    if x1 <= x0 or y1 <= y0:
        return {"mean_luma": 0.0, "std_luma": 0.0, "edge_pct": 0.0, "score": 0, "status": "ERROR"}
    lumas = []
    edges = 0
    total = 0
    for y in range(y0, y1):
        ln = rows[y]
        prev = None
        for x in range(x0, x1):
            i = x * 4
            lu = _luma(ln[i], ln[i + 1], ln[i + 2])
            lumas.append(lu)
            if prev is not None and abs(lu - prev) > 22.0:
                edges += 1
            if y > y0:
                pl = rows[y - 1]
                lu_up = _luma(pl[i], pl[i + 1], pl[i + 2])
                if abs(lu - lu_up) > 22.0:
                    edges += 1
            prev = lu
            total += 1
    mean = sum(lumas) / float(max(1, len(lumas)))
    var = sum((v - mean) ** 2 for v in lumas) / float(max(1, len(lumas)))
    std = math.sqrt(var)
    edge_pct = 100.0 * edges / float(max(1, total * 2))
    # 0 = completely flat/clean, 100 = extremely busy/noisy
    score = int(min(100, round(std * 1.15 + edge_pct * 2.2)))
    status = "PASS" if score <= 22 else ("WARN" if score <= 45 else "FAIL")
    return {
        "zone": {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0},
        "mean_luma": round(mean, 1),
        "std_luma": round(std, 1),
        "edge_pct": round(edge_pct, 2),
        "score": score,
        "status": status,
    }


def audit_cover_bytes(png_bytes: bytes, target_w: int = 630, target_h: int = 500, badge_w: int = 90, badge_h: int = 48, max_kb: int = 3072) -> dict:
    w, h, rows = png_io.decode_png(png_bytes)
    issues = []
    warnings = []
    size_kb = round(len(png_bytes) / 1024.0, 2)
    if (w, h) != (target_w, target_h):
        issues.append("dimensions %dx%d do not match target %dx%d" % (w, h, target_w, target_h))
    src_r = w / float(h)
    tgt_r = target_w / float(target_h)
    drift_pct = round(abs(src_r - tgt_r) / tgt_r * 100.0, 2)
    if size_kb > max_kb:
        issues.append("file size %.1f KB exceeds cap %d KB" % (size_kb, max_kb))
    zone = None
    if badge_w > 0 and badge_h > 0:
        zone = check_region_clutter(w, h, rows, 0, 0, badge_w, badge_h)
        if zone["status"] == "FAIL":
            warnings.append("top-left %dx%d badge zone looks busy (clutter %d/100)" % (badge_w, badge_h, zone["score"]))
        elif zone["status"] == "WARN":
            warnings.append("top-left %dx%d badge zone has moderate detail (clutter %d/100)" % (badge_w, badge_h, zone["score"]))
    return {
        "width": w,
        "height": h,
        "size_kb": size_kb,
        "aspect_drift_pct": drift_pct,
        "badge_zone": zone,
        "errors": issues,
        "warnings": warnings,
        "ok": len(issues) == 0,
    }


def audit_cover_file(path: str, target_w: int = 630, target_h: int = 500, badge_w: int = 90, badge_h: int = 48, max_kb: int = 3072) -> dict:
    with open(path, "rb") as fh:
        return audit_cover_bytes(fh.read(), target_w, target_h, badge_w, badge_h, max_kb)
