#!/usr/bin/env python3
# Made in discord.gg/codeshare · astra-dev.com.tr
"""Bloom filter implementation and command-line tool."""
import argparse
import hashlib
import math
import struct
import sys

MAGIC = b"BLM1"


class BloomFilter:
    def __init__(self, n_items, fp_rate=0.01, m=None, k=None):
        if m is None:
            m = max(8, math.ceil(-n_items * math.log(fp_rate) / math.log(2) ** 2))
        if k is None:
            k = max(1, round(m / max(n_items, 1) * math.log(2)))
        self.m, self.k, self.count = m, k, 0
        self.bits = bytearray((m + 7) // 8)

    def _positions(self, item):
        d = hashlib.sha256(item.encode() if isinstance(item, str) else item).digest()
        h1, h2 = struct.unpack(">QQ", d[:16])
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    def add(self, item):
        for p in self._positions(item):
            self.bits[p >> 3] |= 1 << (p & 7)
        self.count += 1

    def __contains__(self, item):
        return all(self.bits[p >> 3] & (1 << (p & 7)) for p in self._positions(item))

    def fill_ratio(self):
        return sum(bin(b).count("1") for b in self.bits) / self.m

    def estimated_fp(self):
        return self.fill_ratio() ** self.k

    def save(self, path):
        with open(path, "wb") as f:
            f.write(MAGIC + struct.pack(">QIQ", self.m, self.k, self.count) + self.bits)

    @classmethod
    def load(cls, path):
        with open(path, "rb") as f:
            blob = f.read()
        if blob[:4] != MAGIC:
            raise ValueError("not a bloom filter file")
        m, k, count = struct.unpack(">QIQ", blob[4:24])
        bf = cls(1, m=m, k=k)
        bf.bits, bf.count = bytearray(blob[24:]), count
        return bf


def main():
    ap = argparse.ArgumentParser(description="Bloom filter tool")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("input")
    b.add_argument("output")
    b.add_argument("--fp", type=float, default=0.01)
    c = sub.add_parser("check")
    c.add_argument("filter")
    c.add_argument("items", nargs="+")
    i = sub.add_parser("info")
    i.add_argument("filter")
    be = sub.add_parser("bench")
    be.add_argument("--n", type=int, default=100_000)
    be.add_argument("--fp", type=float, default=0.01)
    a = ap.parse_args()

    try:
        if a.cmd == "build":
            items = [l.strip() for l in open(a.input, encoding="utf-8") if l.strip()]
            bf = BloomFilter(len(items), a.fp)
            for it in items:
                bf.add(it)
            bf.save(a.output)
            print(f"{len(items)} items, {bf.m} bits ({len(bf.bits) / 1024:.1f} KB), k={bf.k}")
        elif a.cmd == "check":
            bf = BloomFilter.load(a.filter)
            for it in a.items:
                print(f"{it:<20} {'probably yes' if it in bf else 'definitely no'}")
        elif a.cmd == "info":
            bf = BloomFilter.load(a.filter)
            print(f"bits: {bf.m}  hashes: {bf.k}  items: {bf.count}")
            print(f"fill: {bf.fill_ratio() * 100:.1f}%  est. false positive: {bf.estimated_fp() * 100:.3f}%")
        elif a.cmd == "bench":
            bf = BloomFilter(a.n, a.fp)
            for x in range(a.n):
                bf.add(f"in-{x}")
            assert all(f"in-{x}" in bf for x in range(0, a.n, 97))
            trials = 50_000
            fps = sum(f"out-{x}" in bf for x in range(trials))
            print(f"n={a.n} target={a.fp * 100:.2f}% measured={fps / trials * 100:.2f}% "
                  f"size={len(bf.bits) / 1024:.1f} KB k={bf.k}")
    except (OSError, ValueError) as e:
        print(f"error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
