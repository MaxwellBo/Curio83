#!/usr/bin/env python3
"""
Curio #83 — prompt: "why not pizza hut?"

The edited image hides 1D barcodes in the least significant bit of the red channel.
Decode with ZXing (via pyzxing): EAN-8 20208387 → product name from Open Food Facts.

Answer: Cheese spread (the barcode identifies that product; wordplay vs. expecting Pizza Hut).
"""

from __future__ import annotations

import json
import sys
import urllib.request

try:
    import pyzxing
except ImportError:
    print("Install: pip install pyzxing", file=sys.stderr)
    sys.exit(1)


def fetch_open_food_facts_name(ean: str) -> str | None:
    url = f"https://world.openfoodfacts.org/api/v0/product/{ean}.json"
    req = urllib.request.Request(url, headers={"User-Agent": "Curio83Solver/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.load(resp)
    if data.get("status") != 1:
        return None
    product = data.get("product") or {}
    return product.get("product_name") or product.get("generic_name")


def red_lsb_temp_png(path: str) -> str:
    import tempfile
    from PIL import Image
    import numpy as np

    im = np.array(Image.open(path).convert("RGB"))
    plane = ((im[:, :, 0] & 1) * 255).astype("uint8")
    fd, out = tempfile.mkstemp(suffix=".png")
    import os

    os.close(fd)
    Image.fromarray(plane).save(out)
    return out


def main() -> None:
    import os

    image = "Curio83Edited.png"
    lsb = red_lsb_temp_png(image)
    try:
        reader = pyzxing.BarCodeReader()
        results = reader.decode(lsb) or []
        for row in results:
            fmt = row.get("format", b"").decode()
            raw = row.get("raw", b"").decode()
            print(f"  {fmt}: {raw}")
        ean8 = None
        for row in results:
            if row.get("format") == b"EAN_8":
                ean8 = row.get("raw", b"").decode()
                break
        if not ean8:
            print("No EAN-8 found.", file=sys.stderr)
            sys.exit(2)
        name = fetch_open_food_facts_name(ean8)
        if name:
            print()
            print("Open Food Facts product name:", name)
            print()
            print(
                "Puzzle answer (why not Pizza Hut?): it’s not pizza — the hidden barcode is",
                ean8,
                "→",
                repr(name),
            )
        else:
            print("Could not look up EAN-8 on Open Food Facts.", file=sys.stderr)
            sys.exit(3)
    finally:
        try:
            os.unlink(lsb)
        except OSError:
            pass


if __name__ == "__main__":
    main()
