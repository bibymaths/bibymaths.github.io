#!/usr/bin/env python3
"""Write site/src/data/gallery-places.json: city and country of each gallery photo that has GPS metadata (D-43).

Reads the photos' EXIF (stdlib only): GPS latitude/longitude, where present, is matched offline to the nearest place in a GeoNames city list
(https://download.geonames.org/export/dump/, CC BY 4.0). No coordinate is sent anywhere or written out:
the JSON holds only {"city", "country"} per file name (no years: user decision).

Run once when photos change (the output is committed; the build does not run this):
  python3 scripts/gallery_places.py --geonames <dir with citiesNNN.txt and countryInfo.txt> [--cities cities15000.txt]
"""
from __future__ import annotations

import argparse
import json
import math
import struct
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SITE_ROOT  # the Astro root is the repository root since cutover
OUT = SITE_ROOT / "src" / "data" / "gallery-places.json"


def gallery_dir() -> Path:
    for d in (REPO_ROOT / "static" / "images" / "gallery", SITE_ROOT / "public" / "images" / "gallery"):
        if d.is_dir():
            return d
    raise SystemExit("no gallery folder (static/images/gallery/ or public/images/gallery/)")


# ---------- minimal EXIF reader (JPEG APP1 "Exif", TIFF IFDs) ----------

def _tiff(data: bytes) -> tuple[bytes, str] | None:
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 4 <= len(data) and data[i] == 0xFF:
        marker, size = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker == 0xE1 and data[i + 4:i + 10] == b"Exif\0\0":
            tiff = data[i + 10:i + 2 + size]
            return tiff, "<" if tiff[:2] == b"II" else ">"
        if marker == 0xDA:  # start of scan: no more metadata
            return None
        i += 2 + size
    return None


def _ifd(tiff: bytes, bo: str, offset: int) -> dict[int, object]:
    """tag -> value for ASCII (str), LONG/SHORT (int) and RATIONAL (list[float]) entries."""
    out: dict[int, object] = {}
    if offset <= 0 or offset + 2 > len(tiff):
        return out
    (count,) = struct.unpack(bo + "H", tiff[offset:offset + 2])
    for k in range(count):
        e = offset + 2 + 12 * k
        tag, typ, n = struct.unpack(bo + "HHI", tiff[e:e + 8])
        raw = tiff[e + 8:e + 12]
        size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8}.get(typ)
        if size is None:
            continue
        payload = raw if size * n <= 4 else tiff[struct.unpack(bo + "I", raw)[0]:][: size * n]
        if typ == 2:
            out[tag] = payload.split(b"\0", 1)[0].decode("ascii", "replace").strip()
        elif typ == 3:
            out[tag] = struct.unpack(bo + "H", payload[:2])[0] if n == 1 else list(struct.unpack(bo + "H" * n, payload))
        elif typ == 4:
            out[tag] = struct.unpack(bo + "I", payload[:4])[0]
        elif typ == 5:
            vals = struct.unpack(bo + "II" * n, payload)
            out[tag] = [a / b if b else 0.0 for a, b in zip(vals[::2], vals[1::2])]
        elif typ == 1:
            out[tag] = payload.decode("latin-1")
    return out


def read_exif(path: Path) -> tuple[int | None, tuple[float, float] | None]:
    found = _tiff(path.read_bytes())
    if not found:
        return None, None
    tiff, bo = found
    (ifd0_off,) = struct.unpack(bo + "I", tiff[4:8])
    ifd0 = _ifd(tiff, bo, ifd0_off)
    exif = _ifd(tiff, bo, int(ifd0.get(0x8769, 0)))
    date = exif.get(0x9003) or ifd0.get(0x0132)
    year = int(date[:4]) if isinstance(date, str) and date[:4].isdigit() and date[:4] != "0000" else None
    gps = _ifd(tiff, bo, int(ifd0.get(0x8825, 0)))
    pos = None
    if isinstance(gps.get(2), list) and isinstance(gps.get(4), list):
        dms = lambda v: v[0] + v[1] / 60 + v[2] / 3600
        lat, lon = dms(gps[2]), dms(gps[4])
        if gps.get(1) == "S":
            lat = -lat
        if gps.get(3) == "W":
            lon = -lon
        if lat or lon:
            pos = (lat, lon)
    return year, pos


# ---------- offline reverse geocoding ----------

def load_places(geonames: Path, cities: str) -> list[tuple[float, float, str, str]]:
    countries = {}
    for line in (geonames / "countryInfo.txt").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            cols = line.split("\t")
            countries[cols[0]] = cols[4]
    places = []
    for line in (geonames / cities).read_text(encoding="utf-8").splitlines():
        c = line.split("\t")
        if c[7] == "PPLX":  # a section of a city (district): name the city itself, not the district
            continue
        places.append((float(c[4]), float(c[5]), c[1], countries.get(c[8], c[8])))
    return places


def km(a: tuple[float, float], b: tuple[float, float]) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--geonames", required=True, type=Path, help="folder with the GeoNames files")
    ap.add_argument("--cities", default="cities15000.txt", help="GeoNames city list (default cities15000.txt)")
    ap.add_argument("--max-km", type=float, default=50.0, help="no city when the nearest one is farther than this")
    args = ap.parse_args()

    places = load_places(args.geonames, args.cities)
    result: dict[str, dict] = {}
    for photo in sorted(gallery_dir().iterdir(), key=lambda p: p.name.encode()):
        if photo.suffix.lower() not in (".jpg", ".jpeg"):
            continue
        _, pos = read_exif(photo)
        entry: dict[str, object] = {}
        if pos:
            lat, lon, city, country = min(places, key=lambda p: km(pos, (p[0], p[1])))
            dist = km(pos, (lat, lon))
            if dist <= args.max_km:
                entry.update(city=city, country=country)
            print(f"{photo.name}: {city}, {country} ({dist:.0f} km to the place's centre)" + ("" if dist <= args.max_km else " — too far, left out"))
        if entry:
            result[photo.name] = entry
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(SITE_ROOT)}: {len(result)} photos with a place")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
