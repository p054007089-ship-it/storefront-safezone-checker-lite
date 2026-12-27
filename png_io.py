#!/usr/bin/env python3
"""Zero-dependency PNG reader / writer (Python 3.9+ stdlib only).

decode_png(bytes) -> (width, height, rows) where rows is a list of bytearrays, each width*4 long (RGBA, 8 bit).
Supports non-interlaced 8-bit gray, gray+alpha, RGB, RGBA and palette images (with tRNS). 16-bit and interlaced files raise ValueError.
encode_png(width, height, rows) -> bytes (RGBA, filter 0, deterministic).
"""

from __future__ import annotations

import struct
import zlib

SIG = b"\x89PNG\r\n\x1a\n"


def _chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def encode_png(width: int, height: int, rows) -> bytes:
    if len(rows) != height:
        raise ValueError("row count mismatch")
    raw = bytearray()
    for r in rows:
        if len(r) != width * 4:
            raise ValueError("row length mismatch")
        raw.append(0)
        raw.extend(r)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return SIG + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _chunk(b"IEND", b"")


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def decode_png(data: bytes):
    if data[:8] != SIG:
        raise ValueError("not a PNG file")
    pos = 8
    ihdr = None
    plte = b""
    trns = b""
    idat = bytearray()
    while pos + 8 <= len(data):
        ln, tag = struct.unpack(">I4s", data[pos:pos + 8])
        if pos + 12 + ln > len(data):
            raise ValueError("truncated PNG")
        body = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if tag == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif tag == b"PLTE":
            plte = body
        elif tag == b"tRNS":
            trns = body
        elif tag == b"IDAT":
            idat.extend(body)
        elif tag == b"IEND":
            break
    if ihdr is None:
        raise ValueError("missing IHDR")
    w, h, depth, ctype, _comp, _flt, interlace = ihdr
    if depth != 8 or interlace != 0:
        raise ValueError("only non-interlaced 8-bit PNG files are supported")
    chans = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype)
    if chans is None:
        raise ValueError("unsupported color type")
    stride = w * chans
    raw = zlib.decompress(bytes(idat))
    if len(raw) != (stride + 1) * h:
        raise ValueError("bad pixel data length")
    prev = bytearray(stride)
    rows = []
    p = 0
    for _ in range(h):
        ft = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        if ft == 1:
            for i in range(chans, stride):
                line[i] = (line[i] + line[i - chans]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                left = line[i - chans] if i >= chans else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                left = line[i - chans] if i >= chans else 0
                ul = prev[i - chans] if i >= chans else 0
                line[i] = (line[i] + _paeth(left, prev[i], ul)) & 255
        elif ft != 0:
            raise ValueError("bad filter type")
        prev = line
        out = bytearray(w * 4)
        if ctype == 6:
            out[:] = line
        elif ctype == 2:
            for x in range(w):
                out[x * 4:x * 4 + 4] = bytes((line[x * 3], line[x * 3 + 1], line[x * 3 + 2], 255))
        elif ctype == 0:
            for x in range(w):
                v = line[x]
                out[x * 4:x * 4 + 4] = bytes((v, v, v, 255))
        elif ctype == 4:
            for x in range(w):
                v = line[x * 2]
                out[x * 4:x * 4 + 4] = bytes((v, v, v, line[x * 2 + 1]))
        else:
            for x in range(w):
                i = line[x]
                a = trns[i] if i < len(trns) else 255
                out[x * 4:x * 4 + 4] = bytes((plte[i * 3], plte[i * 3 + 1], plte[i * 3 + 2], a))
        rows.append(out)
    return w, h, rows


def read_png(path):
    with open(path, "rb") as fh:
        return decode_png(fh.read())


def write_png(path, width, height, rows) -> bytes:
    data = encode_png(width, height, rows)
    with open(path, "wb") as fh:
        fh.write(data)
    return data
