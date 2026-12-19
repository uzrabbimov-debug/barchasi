# -*- coding: utf-8 -*-
"""DjVu matn qatlami (TXTz) o'quvchi — sof Python: IFF → BZZ (Burrows–Wheeler + ZP arifmetik dekoder).

Faqat matn qatlami o'qiladi (JB2 rasm dekodlanmaydi). ZP jadvali — DjVuLibre ZPCodec standart jadvali
(default_ztable: p, m, up, dn; 256 yozuv). Manba fayl faqat o'qiladi.
"""
from __future__ import annotations

import struct

ZTABLE = [
    (0x8000, 0x0000, 84, 145), (0x8000, 0x0000, 3, 4), (0x8000, 0x0000, 4, 3), (0x6bbd, 0x10a5, 5, 1), (0x6bbd, 0x10a5, 6, 2), (0x5d45, 0x1f28, 7, 3),
    (0x5d45, 0x1f28, 8, 4), (0x51b9, 0x2bd3, 9, 5), (0x51b9, 0x2bd3, 10, 6), (0x4813, 0x36e3, 11, 7), (0x4813, 0x36e3, 12, 8), (0x3fd5, 0x408c, 13, 9),
    (0x3fd5, 0x408c, 14, 10), (0x38b1, 0x48fd, 15, 11), (0x38b1, 0x48fd, 16, 12), (0x3275, 0x505d, 17, 13), (0x3275, 0x505d, 18, 14), (0x2cfd, 0x56d0, 19, 15),
    (0x2cfd, 0x56d0, 20, 16), (0x2825, 0x5c71, 21, 17), (0x2825, 0x5c71, 22, 18), (0x23ab, 0x615b, 23, 19), (0x23ab, 0x615b, 24, 20), (0x1f87, 0x65a5, 25, 21),
    (0x1f87, 0x65a5, 26, 22), (0x1bbb, 0x6962, 27, 23), (0x1bbb, 0x6962, 28, 24), (0x1845, 0x6ca2, 29, 25), (0x1845, 0x6ca2, 30, 26), (0x1523, 0x6f74, 31, 27),
    (0x1523, 0x6f74, 32, 28), (0x1253, 0x71e6, 33, 29), (0x1253, 0x71e6, 34, 30), (0x0fcf, 0x7404, 35, 31), (0x0fcf, 0x7404, 36, 32), (0x0d95, 0x75d6, 37, 33),
    (0x0d95, 0x75d6, 38, 34), (0x0b9d, 0x7768, 39, 35), (0x0b9d, 0x7768, 40, 36), (0x09e3, 0x78c2, 41, 37), (0x09e3, 0x78c2, 42, 38), (0x0861, 0x79ea, 43, 39),
    (0x0861, 0x79ea, 44, 40), (0x0711, 0x7ae7, 45, 41), (0x0711, 0x7ae7, 46, 42), (0x05f1, 0x7bbe, 47, 43), (0x05f1, 0x7bbe, 48, 44), (0x04f9, 0x7c75, 49, 45),
    (0x04f9, 0x7c75, 50, 46), (0x0425, 0x7d0f, 51, 47), (0x0425, 0x7d0f, 52, 48), (0x0371, 0x7d91, 53, 49), (0x0371, 0x7d91, 54, 50), (0x02d9, 0x7dfe, 55, 51),
    (0x02d9, 0x7dfe, 56, 52), (0x0259, 0x7e5a, 57, 53), (0x0259, 0x7e5a, 58, 54), (0x01ed, 0x7ea6, 59, 55), (0x01ed, 0x7ea6, 60, 56), (0x0193, 0x7ee6, 61, 57),
    (0x0193, 0x7ee6, 62, 58), (0x0149, 0x7f1a, 63, 59), (0x0149, 0x7f1a, 64, 60), (0x010b, 0x7f45, 65, 61), (0x010b, 0x7f45, 66, 62), (0x00d5, 0x7f6b, 67, 63),
    (0x00d5, 0x7f6b, 68, 64), (0x00a5, 0x7f8d, 69, 65), (0x00a5, 0x7f8d, 70, 66), (0x007b, 0x7faa, 71, 67), (0x007b, 0x7faa, 72, 68), (0x0057, 0x7fc3, 73, 69),
    (0x0057, 0x7fc3, 74, 70), (0x003b, 0x7fd7, 75, 71), (0x003b, 0x7fd7, 76, 72), (0x0023, 0x7fe7, 77, 73), (0x0023, 0x7fe7, 78, 74), (0x0013, 0x7ff2, 79, 75),
    (0x0013, 0x7ff2, 80, 76), (0x0007, 0x7ffa, 81, 77), (0x0007, 0x7ffa, 82, 78), (0x0001, 0x7fff, 81, 79), (0x0001, 0x7fff, 82, 80), (0x5695, 0x0000, 9, 85),
    (0x24ee, 0x0000, 86, 226), (0x8000, 0x0000, 5, 6), (0x0d30, 0x0000, 88, 176), (0x481a, 0x0000, 89, 143), (0x0481, 0x0000, 90, 138), (0x3579, 0x0000, 91, 141),
    (0x017a, 0x0000, 92, 112), (0x24ef, 0x0000, 93, 135), (0x007b, 0x0000, 94, 104), (0x1978, 0x0000, 95, 133), (0x0028, 0x0000, 96, 100), (0x10ca, 0x0000, 97, 129),
    (0x000d, 0x0000, 82, 98), (0x0b5d, 0x0000, 99, 127), (0x0034, 0x0000, 76, 72), (0x078a, 0x0000, 101, 125), (0x00a0, 0x0000, 70, 102), (0x050f, 0x0000, 103, 123),
    (0x0117, 0x0000, 66, 60), (0x0358, 0x0000, 105, 121), (0x01ea, 0x0000, 106, 110), (0x0234, 0x0000, 107, 119), (0x0144, 0x0000, 66, 108), (0x0173, 0x0000, 109, 117),
    (0x0234, 0x0000, 60, 54), (0x00f5, 0x0000, 111, 115), (0x0353, 0x0000, 56, 48), (0x00a1, 0x0000, 69, 113), (0x05c5, 0x0000, 114, 134), (0x011a, 0x0000, 65, 59),
    (0x03cf, 0x0000, 116, 132), (0x01aa, 0x0000, 61, 55), (0x0285, 0x0000, 118, 130), (0x0286, 0x0000, 57, 51), (0x01ab, 0x0000, 120, 128), (0x03d3, 0x0000, 53, 47),
    (0x011a, 0x0000, 122, 126), (0x05c5, 0x0000, 49, 41), (0x00ba, 0x0000, 124, 62), (0x08ad, 0x0000, 43, 37), (0x007a, 0x0000, 72, 66), (0x0ccc, 0x0000, 39, 31),
    (0x01eb, 0x0000, 60, 54), (0x1302, 0x0000, 33, 25), (0x02e6, 0x0000, 56, 50), (0x1b81, 0x0000, 29, 131), (0x045e, 0x0000, 52, 46), (0x24ef, 0x0000, 23, 17),
    (0x0690, 0x0000, 48, 40), (0x2865, 0x0000, 23, 15), (0x09de, 0x0000, 42, 136), (0x3987, 0x0000, 137, 7), (0x0dc8, 0x0000, 38, 32), (0x2c99, 0x0000, 21, 139),
    (0x10ca, 0x0000, 140, 172), (0x3b5f, 0x0000, 15, 9), (0x0b5d, 0x0000, 142, 170), (0x5695, 0x0000, 9, 85), (0x078a, 0x0000, 144, 168), (0x8000, 0x0000, 141, 248),
    (0x050f, 0x0000, 146, 166), (0x24ee, 0x0000, 147, 247), (0x0358, 0x0000, 148, 164), (0x0d30, 0x0000, 149, 197), (0x0234, 0x0000, 150, 162), (0x0481, 0x0000, 151, 95),
    (0x0173, 0x0000, 152, 160), (0x017a, 0x0000, 153, 173), (0x00f5, 0x0000, 154, 158), (0x007b, 0x0000, 155, 165), (0x00a1, 0x0000, 70, 156), (0x0028, 0x0000, 157, 161),
    (0x011a, 0x0000, 66, 60), (0x000d, 0x0000, 81, 159), (0x01aa, 0x0000, 62, 56), (0x0034, 0x0000, 75, 71), (0x0286, 0x0000, 58, 52), (0x00a0, 0x0000, 69, 163),
    (0x03d3, 0x0000, 54, 48), (0x0117, 0x0000, 65, 59), (0x05c5, 0x0000, 50, 42), (0x01ea, 0x0000, 167, 171), (0x08ad, 0x0000, 44, 38), (0x0144, 0x0000, 65, 169),
    (0x0ccc, 0x0000, 40, 32), (0x0234, 0x0000, 59, 53), (0x1302, 0x0000, 34, 26), (0x0353, 0x0000, 55, 47), (0x1b81, 0x0000, 30, 174), (0x05c5, 0x0000, 175, 193),
    (0x24ef, 0x0000, 24, 18), (0x03cf, 0x0000, 177, 191), (0x2b74, 0x0000, 178, 222), (0x0285, 0x0000, 179, 189), (0x201d, 0x0000, 180, 218), (0x01ab, 0x0000, 181, 187),
    (0x1715, 0x0000, 182, 216), (0x011a, 0x0000, 183, 185), (0x0fb7, 0x0000, 184, 214), (0x00ba, 0x0000, 69, 61), (0x0a67, 0x0000, 186, 212), (0x01eb, 0x0000, 59, 53),
    (0x06e7, 0x0000, 188, 210), (0x02e6, 0x0000, 55, 49), (0x0496, 0x0000, 190, 208), (0x045e, 0x0000, 51, 45), (0x030d, 0x0000, 192, 206), (0x0690, 0x0000, 47, 39),
    (0x0206, 0x0000, 194, 204), (0x09de, 0x0000, 41, 195), (0x0155, 0x0000, 196, 202), (0x0dc8, 0x0000, 37, 31), (0x00e1, 0x0000, 198, 200), (0x2b74, 0x0000, 199, 243),
    (0x0094, 0x0000, 72, 64), (0x201d, 0x0000, 201, 239), (0x0188, 0x0000, 62, 56), (0x1715, 0x0000, 203, 237), (0x0252, 0x0000, 58, 52), (0x0fb7, 0x0000, 205, 235),
    (0x0383, 0x0000, 54, 48), (0x0a67, 0x0000, 207, 233), (0x0547, 0x0000, 50, 44), (0x06e7, 0x0000, 209, 231), (0x07e2, 0x0000, 46, 38), (0x0496, 0x0000, 211, 229),
    (0x0bc0, 0x0000, 40, 34), (0x030d, 0x0000, 213, 227), (0x1178, 0x0000, 36, 28), (0x0206, 0x0000, 215, 225), (0x19da, 0x0000, 30, 22), (0x0155, 0x0000, 217, 223),
    (0x24ef, 0x0000, 26, 16), (0x00e1, 0x0000, 219, 221), (0x320e, 0x0000, 20, 220), (0x0094, 0x0000, 71, 63), (0x432a, 0x0000, 14, 8), (0x0188, 0x0000, 61, 55),
    (0x447d, 0x0000, 14, 224), (0x0252, 0x0000, 57, 51), (0x5ece, 0x0000, 8, 2), (0x0383, 0x0000, 53, 47), (0x8000, 0x0000, 228, 87), (0x0547, 0x0000, 49, 43),
    (0x481a, 0x0000, 230, 246), (0x07e2, 0x0000, 45, 37), (0x3579, 0x0000, 232, 244), (0x0bc0, 0x0000, 39, 33), (0x24ef, 0x0000, 234, 238), (0x1178, 0x0000, 35, 27),
    (0x1978, 0x0000, 138, 236), (0x19da, 0x0000, 29, 21), (0x2865, 0x0000, 24, 16), (0x24ef, 0x0000, 25, 15), (0x3987, 0x0000, 240, 8), (0x320e, 0x0000, 19, 241),
    (0x2c99, 0x0000, 22, 242), (0x432a, 0x0000, 13, 7), (0x3b5f, 0x0000, 16, 10), (0x447d, 0x0000, 13, 245), (0x5695, 0x0000, 10, 2), (0x5ece, 0x0000, 7, 1),
    (0x8000, 0x0000, 244, 83), (0x8000, 0x0000, 249, 250), (0x5695, 0x0000, 10, 2), (0x481a, 0x0000, 89, 143), (0x481a, 0x0000, 230, 246), (0x0000, 0x0000, 0, 0),
    (0x0000, 0x0000, 0, 0), (0x0000, 0x0000, 0, 0), (0x0000, 0x0000, 0, 0), (0x0000, 0x0000, 0, 0),
]
P = [t[0] for t in ZTABLE]
M = [t[1] for t in ZTABLE]
UP = [t[2] for t in ZTABLE]
DN = [t[3] for t in ZTABLE]
FFZT = [0] * 256
for _i in range(256):
    _j = _i
    while _j & 0x80:
        FFZT[_i] += 1
        _j = (_j << 1) & 0xff


def ffz(x: int) -> int:
    return FFZT[x & 0xff] + 8 if x >= 0xff00 else FFZT[(x >> 8) & 0xff]


class ZP:
    def __init__(self, data: bytes):
        self.data, self.pos = data, 0
        self.a = 0
        self.code = (self._byte() << 8) | self._byte()
        self.delay, self.scount, self.buffer = 25, 0, 0
        self._preload()
        self.fence = self.code if self.code < 0x8000 else 0x7fff

    def _byte(self) -> int:
        if self.pos < len(self.data):
            b = self.data[self.pos]
            self.pos += 1
            return b
        return 0xff

    def _preload(self):
        while self.scount <= 24:
            if self.pos >= len(self.data):
                self.delay -= 1
                if self.delay < 1:
                    raise EOFError("ZP: oqim tugadi")
            self.buffer = ((self.buffer << 8) | self._byte()) & 0xffffffff
            self.scount += 8

    def _lps(self, z: int):
        z = 0x10000 - z
        self.a = self.a + z
        self.code = self.code + z
        shift = ffz(self.a)
        self.scount -= shift
        self.a = (self.a << shift) & 0xffff
        self.code = ((self.code << shift) & 0xffff) | ((self.buffer >> self.scount) & ((1 << shift) - 1))
        if self.scount < 16:
            self._preload()
        self.fence = self.code if self.code < 0x8000 else 0x7fff

    def _mps(self, z: int):
        self.scount -= 1
        self.a = (z << 1) & 0xffff
        self.code = ((self.code << 1) & 0xffff) | ((self.buffer >> self.scount) & 1)
        if self.scount < 16:
            self._preload()
        self.fence = self.code if self.code < 0x8000 else 0x7fff

    def bit(self, ctx: list, i: int) -> int:
        c = ctx[i]
        z = self.a + P[c]
        if z <= self.fence:
            self.a = z
            return c & 1
        b = c & 1
        d = 0x6000 + ((z + self.a) >> 2)
        if z > d:
            z = d
        if z > self.code:
            ctx[i] = DN[c]
            self._lps(z)
            return b ^ 1
        if self.a >= M[c]:
            ctx[i] = UP[c]
        self._mps(z)
        return b

    def raw(self) -> int:
        z = 0x8000 + (self.a >> 1)
        if z > self.code:
            self._lps(z)
            return 1
        self._mps(z)
        return 0


def _decode_raw(zp: ZP, bits: int) -> int:
    n, m = 1, 1 << bits
    while n < m:
        n = (n << 1) | zp.raw()
    return n - m


def _decode_binary(zp: ZP, ctx: list, base: int, bits: int) -> int:
    n, m = 1, 1 << bits
    while n < m:
        n = (n << 1) | zp.bit(ctx, base + n - 1)
    return n - m


def bzz_decode(data: bytes) -> bytes:
    zp = ZP(data)
    ctx = [0] * 300
    out = bytearray()
    while True:
        size = _decode_raw(zp, 24)
        if not size:
            break
        fshift = 0
        if zp.raw():
            fshift += 1
            if zp.raw():
                fshift += 1
        mtf = list(range(256))
        freq = [0, 0, 0, 0]
        fadd = 4
        mtfno = 3
        markerpos = -1
        buf = bytearray(size)
        for i in range(size):
            ctxid = min(2, mtfno)
            if zp.bit(ctx, ctxid):
                mtfno = 0
            elif zp.bit(ctx, 3 + ctxid):
                mtfno = 1
            else:
                base, found = 6, False
                for lo, bits in ((2, 1), (4, 2), (8, 3), (16, 4), (32, 5), (64, 6), (128, 7)):
                    if zp.bit(ctx, base):
                        mtfno = lo + _decode_binary(zp, ctx, base + 1, bits)
                        found = True
                        break
                    base += 1 + (1 << bits) - 1
                if not found:
                    mtfno = 256
                    buf[i] = 0
                    markerpos = i
                    continue
            buf[i] = mtf[mtfno]
            fadd = fadd + (fadd >> fshift)
            if fadd > 0x10000000:
                fadd >>= 24
                freq = [f >> 24 for f in freq]
            fc = fadd + (freq[mtfno] if mtfno < 4 else 0)
            k = mtfno
            while k >= 4:
                mtf[k] = mtf[k - 1]
                k -= 1
            while k > 0 and fc >= freq[k - 1]:
                mtf[k] = mtf[k - 1]
                freq[k] = freq[k - 1]
                k -= 1
            mtf[k] = buf[i]
            freq[k] = fc
        if markerpos < 1 or markerpos >= size:
            raise ValueError("BZZ: marker pozitsiyasi xato")
        count = [0] * 256
        posn = [0] * size
        for i in range(size):
            if i == markerpos:
                continue
            c = buf[i]
            posn[i] = (c << 24) | (count[c] & 0xffffff)
            count[c] += 1
        last = 1
        for i in range(256):
            count[i], last = last, last + count[i]
        res = bytearray(size - 1)
        i, last = 0, size - 1
        while last > 0:
            n = posn[i]
            c = n >> 24
            last -= 1
            res[last] = c
            i = count[c] + (n & 0xffffff)
        if i != markerpos:
            raise ValueError("BZZ: teskari BWT mos kelmadi")
        out += res
    return bytes(out)


def iff_chunks(data: bytes, off: int = 0, end: int | None = None):
    """(id, payload_offset, size, form_type) — ichma-ich FORM lar ham."""
    end = len(data) if end is None else end
    while off + 8 <= end:
        cid = data[off:off + 4].decode("latin-1")
        size = struct.unpack(">I", data[off + 4:off + 8])[0]
        if cid == "FORM":
            ftype = data[off + 8:off + 12].decode("latin-1")
            yield ("FORM", off + 12, size - 4, ftype)
            yield from iff_chunks(data, off + 12, off + 8 + size)
        else:
            yield (cid, off + 8, size, "")
        off += 8 + size + (size & 1)


def page_texts(path: str) -> list[str]:
    """Har bir FORM:DJVU sahifaning TXTz/TXTa matni (sahifa tartibida)."""
    data = open(path, "rb").read()
    if data[:4] == b"AT&T":
        data = data[4:]
    pages, cur = [], None
    for cid, off, size, ftype in iff_chunks(data):
        if cid == "FORM" and ftype == "DJVU":
            if cur is not None:
                pages.append(cur)
            cur = ""
        elif cid in ("TXTz", "TXTa") and cur is not None:
            raw = data[off:off + size]
            if cid == "TXTz":
                raw = bzz_decode(raw)
            n = (raw[0] << 16) | (raw[1] << 8) | raw[2]
            cur = raw[3:3 + n].decode("utf-8", "replace")
    if cur is not None:
        pages.append(cur)
    return pages
