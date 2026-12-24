#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Laboratoire Scientifique Local — Observatoire Terre 3D (1995–2026)
Télécharge, agrège et analyse les VRAIES archives mondiales officielles (zéro donnée inventée) :
  1. Séismes mondiaux (M >= 5.0 et M >= 6.0) : USGS Earthquake Hazards Program API (1995–2026)
  2. Cyclones, ouragans & typhons mondiaux   : NOAA NCEI IBTrACS v04r01 (1995–2026)
  3. Tornades (échelle EF0–EF5)              : NOAA SPC (1995–2025) + NOAA NCEI Storm Events (2026)
     + références publiques Europe / France  : ESWD (https://eswd.eu/) & Keraunos (https://www.keraunos.org/)
  4. Continents & côtes réelles (fond 3D)    : Natural Earth 110m Land (domaine public)

Sortie : terre/terre_catalogue.json (à la racine du site)
"""

import argparse
import collections
import concurrent.futures
import csv
import gzip
import io
import json
import math
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = str(REPO_ROOT / "data" / "terre")
OUT_JSON = str(REPO_ROOT / "terre" / "terre_catalogue.json")

YEAR_MIN = 1995
YEAR_MAX = 2026

URLS = {
    "usgs_api": "https://earthquake.usgs.gov/fdsnws/event/1/query",
    "ibtracs": "https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.since1980.list.v04r01.csv",
    "spc_tornadoes": "https://www.spc.noaa.gov/wcm/data/1950-2025_actual_tornadoes.csv",
    "ncei_index": "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/",
    "natural_earth": "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson",
    "eswd": "https://eswd.eu/",
    "keraunos": "https://www.keraunos.org/",
}

USER_AGENT = "OpenScience3DLab-EarthPipeline/1.0 (+https://github.com/nemesiorel/open-science-3d-lab)"


def http_get_bytes(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def download_file_if_needed(url: str, dest_path: str, force: bool = False) -> None:
    if not force and os.path.isfile(dest_path) and os.path.getsize(dest_path) > 10_000:
        print(f"[CACHE] {os.path.basename(dest_path)} ({os.path.getsize(dest_path):,} octets)")
        return
    print(f"[DL] {url} -> {os.path.basename(dest_path)} ...")
    raw = http_get_bytes(url, timeout=120)
    tmp = dest_path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(raw)
    os.replace(tmp, dest_path)
    print(f"[OK] {os.path.basename(dest_path)} ({len(raw):,} octets)")


def download_usgs_all_years(dest_csv: str, force: bool = False) -> None:
    if not force and os.path.isfile(dest_csv) and os.path.getsize(dest_csv) > 100_000:
        print(f"[CACHE] {os.path.basename(dest_csv)} ({os.path.getsize(dest_csv):,} octets)")
        return

    print(f"[DL] API USGS Séismes M>=5.0 ({YEAR_MIN}–{YEAR_MAX}, année par année) ...")
    today_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def fetch_year(yr: int):
        start = f"{yr}-01-01"
        end = today_iso if yr == YEAR_MAX else f"{yr}-12-31"
        url = (
            f"{URLS['usgs_api']}?format=csv"
            f"&starttime={start}&endtime={end}"
            f"&minmagnitude=5.0&orderby=time"
        )
        raw = http_get_bytes(url, timeout=60).decode("utf-8", errors="replace")
        lines = [ln for ln in raw.splitlines() if ln.strip()]
        return yr, lines

    results = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futs = [pool.submit(fetch_year, yr) for yr in range(YEAR_MIN, YEAR_MAX + 1)]
        for fut in concurrent.futures.as_completed(futs):
            yr, lines = fut.result()
            results[yr] = lines
            print(f"  USGS {yr}: {max(0, len(lines) - 1)} séismes M>=5.0")

    header = None
    total_rows = 0
    tmp = dest_csv + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as out:
        for yr in range(YEAR_MIN, YEAR_MAX + 1):
            lines = results.get(yr, [])
            if not lines:
                continue
            if header is None:
                header = lines[0]
                out.write(header + "\n")
            for ln in lines[1:]:
                out.write(ln + "\n")
                total_rows += 1
    os.replace(tmp, dest_csv)
    print(f"[OK] {os.path.basename(dest_csv)} ({total_rows:,} séismes M>=5.0)")


def download_ncei_2026(dest_gz: str, force: bool = False) -> str:
    if not force and os.path.isfile(dest_gz) and os.path.getsize(dest_gz) > 10_000:
        print(f"[CACHE] {os.path.basename(dest_gz)} ({os.path.getsize(dest_gz):,} octets)")
        return URLS["ncei_index"] + "StormEvents_details-ftp_v1.0_d2026_*.csv.gz"

    print(f"[DL] Recherche archive NOAA NCEI Storm Events 2026 sur {URLS['ncei_index']} ...")
    html = http_get_bytes(URLS["ncei_index"], timeout=45).decode("utf-8", errors="ignore")
    matches = sorted(set(re.findall(r'StormEvents_details-ftp_v1\.0_d2026[^"]+\.csv\.gz', html)))
    if not matches:
        raise RuntimeError("Aucun fichier NCEI StormEvents d2026 trouvé")
    latest = matches[-1]
    full_url = URLS["ncei_index"] + latest
    download_file_if_needed(full_url, dest_gz, force=True)
    return full_url


def safe_float(val, default=None):
    if val is None:
        return default
    s = str(val).strip()
    if not s or s in (" ", "-999", "-999.0"):
        return default
    try:
        v = float(s)
        return v if math.isfinite(v) else default
    except ValueError:
        return default


def pearson_r(xs, ys) -> float:
    n = len(xs)
    if n < 3 or len(ys) != n:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return round(num / (dx * dy), 4)


def linear_slope(xs, ys) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return 0.0
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den, 4)


def classify_quake_zone(lat: float, lon: float) -> str:
    # Grandes zones géophysiques réelles
    if (lon >= 115 or lon <= -65) and (-60 <= lat <= 65):
        if lon >= 115 or lon <= -110 or (lon <= -65 and lat <= 18):
            return "Ceinture de Feu du Pacifique"
    if 18 <= lat <= 48 and -10 <= lon <= 65:
        return "Méditerranée & Moyen-Orient"
    if 5 <= lat <= 50 and 65 < lon < 115:
        return "Asie & Arc Himalayen"
    if -65 <= lat <= 70 and -45 <= lon <= -10:
        return "Dorsale Médio-Atlantique"
    if -65 <= lat < 5 and 20 <= lon < 115:
        return "Océan Indien & Rift Africain"
    return "Autres zones tectoniques"


def saffir_simpson(wind_kmh: float) -> int:
    if wind_kmh >= 252:
        return 5
    if wind_kmh >= 209:
        return 4
    if wind_kmh >= 178:
        return 3
    if wind_kmh >= 154:
        return 2
    if wind_kmh >= 119:
        return 1
    return 0


def parse_usgs_earthquakes(csv_path: str):
    quakes_by_year = {str(y): [] for y in range(YEAR_MIN, YEAR_MAX + 1)}
    yearly_m5 = collections.Counter()
    yearly_m6 = collections.Counter()
    yearly_max_mag = collections.defaultdict(float)
    monthly_counts = collections.Counter()
    zone_counts = collections.Counter()
    major_events = []
    seen_ids = set()

    with open(csv_path, encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ev_id = (row.get("id") or "").strip()
            if ev_id and ev_id in seen_ids:
                continue
            if ev_id:
                seen_ids.add(ev_id)

            t = (row.get("time") or "").strip()
            if len(t) < 7:
                continue
            try:
                yr = int(t[:4])
                mo = int(t[5:7])
            except ValueError:
                continue
            if not (YEAR_MIN <= yr <= YEAR_MAX):
                continue

            lat = safe_float(row.get("latitude"))
            lon = safe_float(row.get("longitude"))
            mag = safe_float(row.get("mag"))
            depth = safe_float(row.get("depth"), 10.0)
            if lat is None or lon is None or mag is None or mag < 5.0:
                continue

            yearly_m5[yr] += 1
            if mag >= 6.0:
                yearly_m6[yr] += 1
            if mag > yearly_max_mag[yr]:
                yearly_max_mag[yr] = mag
            monthly_counts[mo] += 1
            zone_counts[classify_quake_zone(lat, lon)] += 1

            # Compact : [lat, lon, mag, depth_km, month]
            quakes_by_year[str(yr)].append([
                round(lat, 2),
                round(lon, 2),
                round(mag, 1),
                round(max(0.0, depth), 1),
                mo,
            ])

            if mag >= 6.5:
                major_events.append({
                    "year": yr,
                    "month": mo,
                    "date": t[:10],
                    "lat": round(lat, 2),
                    "lon": round(lon, 2),
                    "mag": round(mag, 1),
                    "depth_km": round(max(0.0, depth), 1),
                    "place": (row.get("place") or "").strip()[:72],
                })

    major_events.sort(key=lambda e: (-e["mag"], e["date"]))
    return {
        "by_year": quakes_by_year,
        "yearly_m5": yearly_m5,
        "yearly_m6": yearly_m6,
        "yearly_max_mag": yearly_max_mag,
        "monthly": monthly_counts,
        "zones": zone_counts,
        "major": major_events[:400],
        "total_m5": sum(yearly_m5.values()),
        "total_m6": sum(yearly_m6.values()),
    }


def parse_ibtracs_cyclones(csv_path: str):
    storms = {}
    with open(csv_path, encoding="utf-8", errors="replace") as f:
        reader = csv.reader(f)
        headers = next(reader)
        _units = next(reader)  # 2e ligne IBTrACS = unités
        idx = {h.strip(): i for i, h in enumerate(headers)}

        i_sid = idx["SID"]
        i_season = idx["SEASON"]
        i_basin = idx["BASIN"]
        i_name = idx["NAME"]
        i_time = idx["ISO_TIME"]
        i_lat = idx["LAT"]
        i_lon = idx["LON"]
        i_wmo_w = idx.get("WMO_WIND")
        i_usa_w = idx.get("USA_WIND")
        i_tok_w = idx.get("TOKYO_WIND")
        i_bom_w = idx.get("BOM_WIND")
        i_reu_w = idx.get("REUNION_WIND")
        i_wmo_p = idx.get("WMO_PRES")
        i_usa_p = idx.get("USA_PRES")
        i_spd = idx.get("STORM_SPEED")

        for row in reader:
            if len(row) <= i_lon:
                continue
            try:
                season = int(row[i_season])
            except ValueError:
                continue
            if not (YEAR_MIN <= season <= YEAR_MAX):
                continue

            lat = safe_float(row[i_lat])
            lon = safe_float(row[i_lon])
            if lat is None or lon is None:
                continue
            if lon > 180.0:
                lon -= 360.0

            # Meilleure mesure officielle de vent (nœuds -> km/h)
            wind_kt = None
            for col_i in (i_usa_w, i_wmo_w, i_tok_w, i_bom_w, i_reu_w):
                if col_i is not None and col_i < len(row):
                    w = safe_float(row[col_i])
                    if w is not None and w > 0:
                        wind_kt = w
                        break
            wind_kmh = round(wind_kt * 1.852, 1) if wind_kt else 0.0

            pres = None
            for col_i in (i_usa_p, i_wmo_p):
                if col_i is not None and col_i < len(row):
                    p = safe_float(row[col_i])
                    if p is not None and 800 <= p <= 1050:
                        pres = p
                        break

            spd_kt = safe_float(row[i_spd]) if (i_spd is not None and i_spd < len(row)) else None
            spd_kmh = round(spd_kt * 1.852, 1) if (spd_kt is not None and 0 <= spd_kt <= 120) else None

            iso_t = row[i_time].strip()
            mo = int(iso_t[5:7]) if len(iso_t) >= 7 and iso_t[5:7].isdigit() else 1
            date_iso = iso_t[:10] if len(iso_t) >= 10 else f"{season}-01-01"

            sid = row[i_sid].strip()
            st = storms.get(sid)
            if st is None:
                name = row[i_name].strip()
                if not name or name.upper() in ("NOT_NAMED", "UNNAMED"):
                    name = f"SYST-{sid[-5:]}"
                basin = row[i_basin].strip() or "NA"
                st = {
                    "sid": sid,
                    "year": season,
                    "month": mo,
                    "basin": basin,
                    "name": name,
                    "start_date": date_iso,
                    "end_date": date_iso,
                    "max_wind_kmh": wind_kmh,
                    "min_pres_hpa": pres,
                    "speeds": [],
                    "pts": [],
                    "lat_sum": 0.0,
                }
                storms[sid] = st
            else:
                if date_iso < st["start_date"]:
                    st["start_date"] = date_iso
                if date_iso > st["end_date"]:
                    st["end_date"] = date_iso
                if wind_kmh > st["max_wind_kmh"]:
                    st["max_wind_kmh"] = wind_kmh
                if pres is not None and (st["min_pres_hpa"] is None or pres < st["min_pres_hpa"]):
                    st["min_pres_hpa"] = pres

            if spd_kmh is not None:
                st["speeds"].append(spd_kmh)
            st["lat_sum"] += lat
            st["pts"].append([round(lat, 2), round(lon, 2), round(wind_kmh)])

    by_year = {str(y): [] for y in range(YEAR_MIN, YEAR_MAX + 1)}
    yearly_counts = collections.Counter()
    yearly_cat45 = collections.Counter()
    yearly_max_wind = collections.defaultdict(float)
    yearly_speeds = collections.defaultdict(list)
    monthly_counts = collections.Counter()
    monthly_north = collections.Counter()
    monthly_south = collections.Counter()
    basin_counts = collections.Counter()
    top_cyclones = []

    for st in storms.values():
        pts = st["pts"]
        if len(pts) < 2:
            continue
        # Sous-échantillonnage intelligent pour garder <= 12 points par trajectoire tout en conservant début, pic et fin
        if len(pts) > 12:
            peak_idx = max(range(len(pts)), key=lambda i: pts[i][2])
            step = (len(pts) - 1) / 10.0
            indices = sorted(set([0, len(pts) - 1, peak_idx] + [round(i * step) for i in range(11)]))
            track = [pts[i] for i in indices]
        else:
            track = pts

        yr = st["year"]
        avg_lat = st["lat_sum"] / len(pts)
        rot = "CCW" if avg_lat >= 0 else "CW"
        avg_spd = round(sum(st["speeds"]) / len(st["speeds"]), 1) if st["speeds"] else 18.0
        cat = saffir_simpson(st["max_wind_kmh"])
        try:
            d0 = datetime.strptime(st["start_date"], "%Y-%m-%d")
            d1 = datetime.strptime(st["end_date"], "%Y-%m-%d")
            dur_days = max(1, (d1 - d0).days + 1)
        except ValueError:
            dur_days = 1

        entry = {
            "name": st["name"],
            "basin": st["basin"],
            "month": st["month"],
            "start_date": st["start_date"],
            "end_date": st["end_date"],
            "duration_days": dur_days,
            "max_wind_kmh": round(st["max_wind_kmh"], 1),
            "min_pres_hpa": round(st["min_pres_hpa"], 1) if st["min_pres_hpa"] else None,
            "speed_kmh": avg_spd,
            "category": cat,
            "rotation": rot,
            "track": track,
        }
        by_year[str(yr)].append(entry)
        yearly_counts[yr] += 1
        if cat >= 4:
            yearly_cat45[yr] += 1
        if st["max_wind_kmh"] > yearly_max_wind[yr]:
            yearly_max_wind[yr] = st["max_wind_kmh"]
        yearly_speeds[yr].append(avg_spd)
        monthly_counts[st["month"]] += 1
        if avg_lat >= 0:
            monthly_north[st["month"]] += 1
        else:
            monthly_south[st["month"]] += 1
        basin_counts[st["basin"]] += 1

        if st["max_wind_kmh"] >= 230:
            top_cyclones.append({
                "year": yr,
                "name": st["name"],
                "basin": st["basin"],
                "max_wind_kmh": round(st["max_wind_kmh"], 1),
                "category": cat,
                "rotation": rot,
            })

    top_cyclones.sort(key=lambda c: (-c["max_wind_kmh"], -c["year"]))
    return {
        "by_year": by_year,
        "yearly_counts": yearly_counts,
        "yearly_cat45": yearly_cat45,
        "yearly_max_wind": yearly_max_wind,
        "yearly_speeds": yearly_speeds,
        "monthly": monthly_counts,
        "monthly_north": monthly_north,
        "monthly_south": monthly_south,
        "basins": basin_counts,
        "top": top_cyclones[:80],
        "total": sum(yearly_counts.values()),
    }


def parse_tornadoes(spc_csv: str, ncei_2026_gz: str):
    by_year = {str(y): [] for y in range(YEAR_MIN, YEAR_MAX + 1)}
    yearly_counts = collections.Counter()
    yearly_ef3plus = collections.Counter()
    yearly_max_ef = collections.defaultdict(int)
    monthly_counts = collections.Counter()
    ef_dist = collections.Counter({f"EF{i}": 0 for i in range(6)})
    state_counts = collections.Counter()

    # 1. NOAA SPC 1995–2025
    with open(spc_csv, encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                yr = int(row["yr"])
                mo = int(row["mo"])
            except (ValueError, KeyError):
                continue
            if not (YEAR_MIN <= yr <= 2025):
                continue

            slat = safe_float(row.get("slat"))
            slon = safe_float(row.get("slon"))
            if slat is None or slon is None or (slat == 0.0 and slon == 0.0):
                continue
            elat = safe_float(row.get("elat"), slat)
            elon = safe_float(row.get("elon"), slon)
            if elat == 0.0 and elon == 0.0:
                elat, elon = slat, slon

            try:
                mag_raw = int(row.get("mag", "0"))
            except ValueError:
                mag_raw = 0
            ef = max(0, min(5, mag_raw)) if mag_raw >= 0 else 0

            yearly_counts[yr] += 1
            if ef >= 3:
                yearly_ef3plus[yr] += 1
            if ef > yearly_max_ef[yr]:
                yearly_max_ef[yr] = ef
            monthly_counts[mo] += 1
            ef_dist[f"EF{ef}"] += 1
            st = (row.get("st") or "").strip()
            if st:
                state_counts[st] += 1

            # Compact : [slat, slon, elat, elon, ef, month]
            by_year[str(yr)].append([
                round(slat, 2),
                round(slon, 2),
                round(elat, 2),
                round(elon, 2),
                ef,
                mo,
            ])

    # 2. NOAA NCEI Storm Events 2026 (confirmées 2026)
    with gzip.open(ncei_2026_gz, mode="rt", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row.get("EVENT_TYPE") or "").strip().lower() != "tornado":
                continue
            try:
                yr = int(row.get("YEAR", "2026"))
            except ValueError:
                yr = 2026
            if yr != 2026:
                continue

            slat = safe_float(row.get("BEGIN_LAT"))
            slon = safe_float(row.get("BEGIN_LON"))
            if slat is None or slon is None:
                continue
            elat = safe_float(row.get("END_LAT"), slat)
            elon = safe_float(row.get("END_LON"), slon)

            mo_name = (row.get("MONTH_NAME") or "").strip().lower()
            mo_map = {
                "january": 1, "february": 2, "march": 3, "april": 4,
                "may": 5, "june": 6, "july": 7, "august": 8,
                "september": 9, "october": 10, "november": 11, "december": 12,
            }
            mo = mo_map.get(mo_name, 1)

            scale_str = (row.get("TOR_F_SCALE") or "EF0").strip().upper()
            m_ef = re.search(r"([0-5])", scale_str)
            ef = int(m_ef.group(1)) if m_ef else 0

            yearly_counts[2026] += 1
            if ef >= 3:
                yearly_ef3plus[2026] += 1
            if ef > yearly_max_ef[2026]:
                yearly_max_ef[2026] = ef
            monthly_counts[mo] += 1
            ef_dist[f"EF{ef}"] += 1
            st = (row.get("STATE") or "").strip()[:16]
            if st:
                state_counts[st] += 1

            by_year["2026"].append([
                round(slat, 2),
                round(slon, 2),
                round(elat, 2),
                round(elon, 2),
                ef,
                mo,
            ])

    return {
        "by_year": by_year,
        "yearly_counts": yearly_counts,
        "yearly_ef3plus": yearly_ef3plus,
        "yearly_max_ef": yearly_max_ef,
        "monthly": monthly_counts,
        "ef_dist": dict(ef_dist),
        "states": state_counts,
        "total": sum(yearly_counts.values()),
    }


def parse_land_polygons(geojson_path: str):
    with open(geojson_path, encoding="utf-8") as f:
        gj = json.load(f)
    polys = []
    for feat in gj.get("features", []):
        geom = feat.get("geometry") or {}
        gtype = geom.get("type")
        coords = geom.get("coordinates") or []
        if gtype == "Polygon":
            rings = [coords[0]]
        elif gtype == "MultiPolygon":
            rings = [p[0] for p in coords if p]
        else:
            continue
        for ring in rings:
            if len(ring) < 3:
                continue
            pts = [[round(pt[0], 1), round(pt[1], 1)] for pt in ring]
            polys.append(pts)
    return polys


def valider_catalogue(payload: dict) -> None:
    """Validation stricte : lève ValueError si le catalogue est incomplet, tronqué ou corrompu."""
    if not isinstance(payload, dict):
        raise ValueError("Catalogue invalide : dictionnaire attendu")

    meta = payload.get("meta") or {}
    if meta.get("year_min") != YEAR_MIN or meta.get("year_max") != YEAR_MAX:
        raise ValueError(f"Plage d'années invalide : {meta.get('year_min')}–{meta.get('year_max')}")

    yearly = payload.get("yearly_stats") or []
    if len(yearly) != (YEAR_MAX - YEAR_MIN + 1):
        raise ValueError(f"Chronologie incomplète : {len(yearly)} années au lieu de {YEAR_MAX - YEAR_MIN + 1}")

    totals = payload.get("totals") or {}
    for k in ("earthquakes_m5", "earthquakes_m6", "cyclones", "tornadoes"):
        val = totals.get(k, 0)
        if not isinstance(val, int) or val <= 0:
            raise ValueError(f"Total nul ou invalide pour {k}: {val}")

    corr = (payload.get("correlations") or {}).get("yearly_pearson") or {}
    for pair in ("earthquakes_vs_cyclones", "earthquakes_vs_tornadoes", "cyclones_vs_tornadoes"):
        rv = corr.get(pair)
        if rv is None or not isinstance(rv, (int, float)) or not math.isfinite(rv) or not (-1.0 <= rv <= 1.0):
            raise ValueError(f"Corrélation invalide pour {pair}: {rv}")


def build_catalogue(download: bool = True, force: bool = False, data_dir: str = DATA_DIR, out_json: str = OUT_JSON) -> dict:
    os.makedirs(data_dir, exist_ok=True)
    usgs_path = os.path.join(data_dir, "usgs_seismes_1995_2026.csv")
    ibtracs_path = os.path.join(data_dir, "ibtracs.since1980.list.v04r01.csv")
    spc_path = os.path.join(data_dir, "1950-2025_actual_tornadoes.csv")
    ncei_path = os.path.join(data_dir, "ncei_stormevents_2026.csv.gz")
    land_path = os.path.join(data_dir, "ne_110m_land.geojson")

    ncei_source_url = URLS["ncei_index"]
    if download:
        download_usgs_all_years(usgs_path, force=force)
        download_file_if_needed(URLS["ibtracs"], ibtracs_path, force=force)
        download_file_if_needed(URLS["spc_tornadoes"], spc_path, force=force)
        ncei_source_url = download_ncei_2026(ncei_path, force=force)
        download_file_if_needed(URLS["natural_earth"], land_path, force=force)

    print("[CALC] Analyse USGS Séismes (1995–2026)...")
    eq = parse_usgs_earthquakes(usgs_path)
    print(f"       -> {eq['total_m5']:,} séismes M>=5.0 ({eq['total_m6']:,} grands séismes M>=6.0)")

    print("[CALC] Analyse NOAA IBTrACS Cyclones / Ouragans / Typhons (1995–2026)...")
    cy = parse_ibtracs_cyclones(ibtracs_path)
    print(f"       -> {cy['total']:,} systèmes tropicaux suivis")

    print("[CALC] Analyse NOAA SPC (1995–2025) + NCEI (2026) Tornades...")
    to = parse_tornadoes(spc_path, ncei_path)
    print(f"       -> {to['total']:,} tornades réelles (EF0–EF5)")

    print("[CALC] Extraction continents réels Natural Earth 110m...")
    land_polys = parse_land_polygons(land_path)
    print(f"       -> {len(land_polys)} polygones côtiers")

    # Comptage géométrique strict sur le VRAI SOL du continent africain (hors océan Atlantique Sud, Grèce et Mer Rouge)
    def point_in_poly(lon, lat, poly):
        inside = False
        n = len(poly)
        p1x, p1y = poly[0]
        for i in range(1, n + 1):
            p2x, p2y = poly[i % n]
            if min(p1y, p2y) < lat <= max(p1y, p2y) and lon <= max(p1x, p2x):
                if p1y != p2y:
                    xinters = (lat - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                if p1x == p2x or lon <= xinters:
                    inside = not inside
            p1x, p1y = p2x, p2y
        return inside

    def is_on_african_soil(lat, lon):
        if not (-35.0 <= lat <= 37.3 and -17.6 <= lon <= 51.5):
            return False
        if lat > 35.9 and lon < 9.5:
            return False
        if lat > 33.0 and 11.6 < lon < 25.0:
            return False
        if lat > 31.7 and lon >= 25.0:
            return False
        if lat >= 12.5:
            red_sea_lon = 32.5 + (30.0 - lat) * (43.5 - 32.5) / (30.0 - 12.5)
            if lon > red_sea_lon:
                return False
        if lat < 4.2 and lon < 8.5:
            return False
        return any(point_in_poly(lon, lat, p) for p in land_polys)

    af_soil_m5 = 0
    af_soil_m6 = 0
    af_soil_2011_m5 = 0
    af_soil_2011_m6 = 0
    for yr_str, qs in eq["by_year"].items():
        for lat, lon, mag, _dep, _mo in qs:
            if is_on_african_soil(lat, lon):
                af_soil_m5 += 1
                if mag >= 6.0:
                    af_soil_m6 += 1
                if yr_str == "2011":
                    af_soil_2011_m5 += 1
                    if mag >= 6.0:
                        af_soil_2011_m6 += 1

    years = list(range(YEAR_MIN, YEAR_MAX + 1))
    yearly_stats = []
    for y in years:
        spds = cy["yearly_speeds"].get(y, [])
        avg_spd = round(sum(spds) / len(spds), 1) if spds else 0.0
        yearly_stats.append({
            "year": y,
            "earthquakes_m5": eq["yearly_m5"][y],
            "earthquakes_m6": eq["yearly_m6"][y],
            "earthquakes_max_mag": round(eq["yearly_max_mag"][y], 1),
            "cyclones": cy["yearly_counts"][y],
            "cyclones_cat45": cy["yearly_cat45"][y],
            "cyclones_max_wind_kmh": round(cy["yearly_max_wind"][y], 1),
            "cyclones_avg_speed_kmh": avg_spd,
            "tornadoes": to["yearly_counts"][y],
            "tornadoes_ef3plus": to["yearly_ef3plus"][y],
            "tornadoes_max_ef": to["yearly_max_ef"][y],
        })

    # Saisonnalité mensuelle (12 mois)
    month_names = ["Jan", "Fév", "Mar", "Avr", "Mai", "Jun", "Jul", "Aoû", "Sep", "Oct", "Nov", "Déc"]
    monthly_seasonality = []
    for m in range(1, 13):
        monthly_seasonality.append({
            "month": m,
            "label": month_names[m - 1],
            "earthquakes": eq["monthly"][m],
            "cyclones": cy["monthly"][m],
            "cyclones_north": cy["monthly_north"][m],
            "cyclones_south": cy["monthly_south"][m],
            "tornadoes": to["monthly"][m],
        })

    # Corrélations réelles (Pearson annuel sur années complètes 1995-2025 + global 1995-2026, et saisonnalité mensuelle)
    y_eq = [s["earthquakes_m5"] for s in yearly_stats]
    y_cy = [s["cyclones"] for s in yearly_stats]
    y_to = [s["tornadoes"] for s in yearly_stats]

    m_eq = [s["earthquakes"] for s in monthly_seasonality]
    m_cy = [s["cyclones"] for s in monthly_seasonality]
    m_to = [s["tornadoes"] for s in monthly_seasonality]

    # Tendances sur années complètes (1995..2025 pour ne pas biaiser par 2026 en cours)
    full_yrs = list(range(YEAR_MIN, 2026))
    full_eq = [eq["yearly_m5"][y] for y in full_yrs]
    full_cy = [cy["yearly_counts"][y] for y in full_yrs]
    full_to = [to["yearly_counts"][y] for y in full_yrs]

    corr = {
        "yearly_pearson": {
            "earthquakes_vs_cyclones": pearson_r(y_eq, y_cy),
            "earthquakes_vs_tornadoes": pearson_r(y_eq, y_to),
            "cyclones_vs_tornadoes": pearson_r(y_cy, y_to),
        },
        "monthly_pearson": {
            "earthquakes_vs_cyclones": pearson_r(m_eq, m_cy),
            "earthquakes_vs_tornadoes": pearson_r(m_eq, m_to),
            "cyclones_vs_tornadoes": pearson_r(m_cy, m_to),
        },
        "trends_per_decade_1995_2025": {
            "earthquakes_m5": round(linear_slope(full_yrs, full_eq) * 10, 1),
            "cyclones": round(linear_slope(full_yrs, full_cy) * 10, 1),
            "tornadoes": round(linear_slope(full_yrs, full_to) * 10, 1),
        },
        "seasonality_ratio_max_min": {
            "earthquakes": round(max(m_eq) / max(1, min(m_eq)), 2),
            "cyclones_north": round(max(s["cyclones_north"] for s in monthly_seasonality) / max(1, min(s["cyclones_north"] for s in monthly_seasonality)), 2),
            "tornadoes": round(max(m_to) / max(1, min(m_to)), 2),
        },
    }

    basin_labels = {
        "WP": "Pacifique Ouest (Typhons)",
        "NA": "Atlantique Nord (Ouragans)",
        "EP": "Pacifique Est (Ouragans)",
        "SI": "Océan Indien Sud (Cyclones)",
        "SP": "Pacifique Sud (Cyclones)",
        "NI": "Océan Indien Nord (Cyclones)",
        "SA": "Atlantique Sud",
    }

    payload = {
        "meta": {
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "year_min": YEAR_MIN,
            "year_max": YEAR_MAX,
            "note_2026": f"Année 2026 en cours jusqu'au {datetime.now(timezone.utc).strftime('%Y-%m-%d')} (USGS + IBTrACS v04r01 + NOAA NCEI Storm Events 2026).",
            "sources": {
                "earthquakes": URLS["usgs_api"],
                "cyclones": URLS["ibtracs"],
                "tornadoes_us_1995_2025": URLS["spc_tornadoes"],
                "tornadoes_us_2026": ncei_source_url,
                "tornadoes_europe_ref": URLS["eswd"],
                "tornadoes_france_ref": URLS["keraunos"],
                "land_coastlines": URLS["natural_earth"],
            },
        },
        "totals": {
            "earthquakes_m5": eq["total_m5"],
            "earthquakes_m6": eq["total_m6"],
            "cyclones": cy["total"],
            "tornadoes": to["total"],
        },
        "yearly_stats": yearly_stats,
        "monthly_seasonality": monthly_seasonality,
        "correlations": corr,
        "geographic_distribution": {
            "earthquake_zones": [{"name": k, "count": v} for k, v in eq["zones"].most_common()],
            "cyclone_basins": [
                {"code": k, "name": basin_labels.get(k, k), "count": v}
                for k, v in cy["basins"].most_common()
            ],
            "tornado_top_states": [{"state": k, "count": v} for k, v in to["states"].most_common(12)],
            "africa_truth": {
                "soil_earthquakes_m5_1995_2026": af_soil_m5,
                "soil_earthquakes_m6_1995_2026": af_soil_m6,
                "soil_earthquakes_m5_2011": af_soil_2011_m5,
                "soil_earthquakes_m6_2011": af_soil_2011_m6,
                "world_share_pct": round(100.0 * af_soil_m5 / max(1, eq["total_m5"]), 2),
                "avg_per_year": round(af_soil_m5 / 32.0, 1),
            },
        },
        "tornado_ef_distribution": to["ef_dist"],
        "africa_bias_audit": {
            "africa_soil_earthquakes_m5": af_soil_m5,
            "world_earthquakes_m5": eq["total_m5"],
            "africa_world_share_pct": round(100.0 * af_soil_m5 / max(1, eq["total_m5"]), 2),
            "tornadoes_us_noaa_spc": to["total"],
            "tornadoes_africa_in_noaa_spc": 0,
            "wmo_gbon_station_deficit_factor": 8.0,
            "unesco_2021_ssa_rd_share_pct": 0.42,
            "unesco_2021_ssa_publications_share_pct": 1.8,
            "era5_makepe_days_1995_2006": 4383,
            "era5_makepe_max_gust_kmh": 41.8,
            "era5_grid_resolution_km": "25-31",
            "cameroon_tribune_douala_roof_storms": ["2004-04", "2005-04"],
            "sources": [
                "USGS Earthquake Archive 1995-2026 (local CSV)",
                "NOAA SPC Tornado Archive 1995-2026 (US only, local CSV)",
                "WMO GBON / SOFF (wmo.int)",
                "UNESCO Science Report 2021 (unesco.org)",
                "ECMWF ERA5 Open-Meteo 4.08N 9.74E (1995-2006) & Cameroon Tribune (AllAfrica 2004/2005)",
            ],
        },
        "nutrient_budget": {
            "bodele_sahara_dust_leaving_mt_per_year": 182.0,
            "amazon_dust_deposited_mt_per_year": 27.7,
            "bodele_phosphorus_tons_per_year": 22000,
            "lightning_nitrogen_fixation_tg_n_per_year": [2.0, 8.0],
            "congo_basin_lightning_role": "Majorité des grands foyers mondiaux d'éclairs en Afrique (NASA TRMM/LIS)",
            "sources": [
                "Hongbin Yu et al. (Geophysical Research Letters, 2015 — NASA CALIPSO)",
                "Schumann & Huntrieser (Atmospheric Chemistry and Physics, 2007 — foudre & azote)",
                "Rachel Albrecht et al. (BAMS, 2016 — NASA TRMM/LIS)",
            ],
        },
        "dora_sites_metrics": [
            {"site": "Lost City (Atlantique Nord)", "lat": 30.13, "lon": -42.12, "depth_m": -750, "core_m": 1268, "medium": "Eau de mer + manteau péridotite (serpentinisation H2/CH4)", "source": "Kelley et al. (Nature 2001) & Lissenberg et al. IODP 399 (Science 2024)"},
            {"site": "Mine de Mponeng (Afrique du Sud)", "lat": -26.44, "lon": 27.43, "depth_m": -3840, "core_m": 3840, "medium": "Eau de fracture radiolyse H2 (Desulforudis audaxviator)", "source": "Chivian & Onstott (Science 2008)"},
            {"site": "Mine de Kidd Creek (Canada)", "lat": 48.69, "lon": -81.37, "depth_m": -2400, "core_m": 2900, "medium": "Eau liquide isolée > 1,5 milliard d'années riche en H2/soufre", "source": "Sherwood Lollar et al. (Nature 2013 & 2016)"},
            {"site": "Dallol (Danakil, Éthiopie)", "lat": 14.24, "lon": 40.30, "depth_m": -130, "core_m": 0, "medium": "Saumures hyperacides MgCl2 chaotropiques — barrière absolue à la vie active", "source": "Belilla et al. (Nature Ecology & Evolution 2019)"},
            {"site": "South Chamorro (Mariannes)", "lat": 13.78, "lon": 146.00, "depth_m": -2930, "core_m": 0, "medium": "Volcan de boue serpentinitique alcaline riche en méthane/hydrogène", "source": "Mottl et al. (Geochemistry Geophysics Geosystems 2003)"},
            {"site": "Ophiolite de Samail (Oman)", "lat": 22.88, "lon": 58.70, "depth_m": 400, "core_m": 400, "medium": "Sources hyperalcalines à l'air libre produisant H2/CH4 abiotiques", "source": "Kelemen et al. / Oman Drilling Project (2020)"},
            {"site": "Titan (Lune de Saturne — hors eau)", "lat": 78.0, "lon": 0.0, "depth_m": 0, "core_m": 0, "medium": "Lacs de méthane/éthane liquides à ~94 K (solvant non aqueux)", "source": "Benner, Ricardo & Carrigan (Curr. Opin. Chem. Biol. 2004)"},
        ],
        "earthquakes_major": eq["major"],
        "top_cyclones": cy["top"],
        "earthquakes_by_year": eq["by_year"],
        "cyclones_by_year": cy["by_year"],
        "tornadoes_by_year": to["by_year"],
        "land_polygons": land_polys,
    }

    valider_catalogue(payload)

    os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
    tmp = out_json + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, out_json)
    size_mb = os.path.getsize(out_json) / (1024 * 1024)
    print(f"[OK] Catalogue écrit : {out_json} ({size_mb:.2f} Mo)")
    print(f"     Corrélations annuelles  : {corr['yearly_pearson']}")
    print(f"     Corrélations mensuelles : {corr['monthly_pearson']}")
    print(f"     Ratio saisonnalité max/min : {corr['seasonality_ratio_max_min']}")
    return payload


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Agrégateur scientifique Observatoire Terre 1995–2026")
    parser.add_argument("--data-dir", default=DATA_DIR, help="Dossier de cache des archives USGS/NOAA")
    parser.add_argument("--output", default=OUT_JSON, help="Chemin du catalogue JSON de sortie")
    parser.add_argument("--no-download", action="store_true", help="Utilise uniquement les archives locales déjà téléchargées")
    parser.add_argument("--force", action="store_true", help="Retélécharge toutes les archives officielles")
    parser.add_argument("--verify-only", action="store_true", help="Valide uniquement le catalogue JSON existant sans recalculer")
    args = parser.parse_args(argv)
    if args.verify_only:
        with open(args.output, encoding="utf-8") as f:
            payload = json.load(f)
        valider_catalogue(payload)
        t = payload["totals"]
        print(
            f"[OK] Catalogue Terre vérifié : {args.output} "
            f"(M>=5: {t['earthquakes_m5']:,}, M>=6: {t['earthquakes_m6']:,}, "
            f"cyclones: {t['cyclones']:,}, tornades: {t['tornadoes']:,})"
        )
        return 0
    build_catalogue(download=not args.no_download, force=args.force, data_dir=args.data_dir, out_json=args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
