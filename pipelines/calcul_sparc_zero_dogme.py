#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CALCULATEUR ASTROPHYSIQUE SPARC ZÉRO-DOGME (175 GALAXIES RÉELLES)
Source publique : Lelli, McGaugh & Schombert (2016), SPARC Database (https://astroweb.cwru.edu/SPARC/).

Compare 4 modèles mathématiques directement sur les ~3 391 mesures Doppler brutes (Rad, Vobs, errV, Vgas, Vdisk, Vbul) :
  1. baryons_only        (0 paramètre)   : Matière visible seule (gaz + étoiles)
  2. rar_a0_elastic      (1 paramètre)   : Loi d'accélération radiale / réponse élastique du vide à 1 constante universelle a0
  3. power_law_free      (2 paramètres)  : Loi empirique libre en puissance g_obs = g_bar * (1 + (g_c / g_bar)^gamma)
  4. halo_iso_per_galaxy (350 paramètres): Halo sphérique pseudo-isotherme ajusté individuellement par galaxie (2 params x 175)
"""

import glob
import json
import math
import os
import re
import statistics

BASE = os.environ.get("OBSERVATOIRE_MODULE") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sparc")
ROT_DIR = os.path.join(BASE, "data", "rotmod")
JSON_OUT = os.path.join(BASE, "sparc_models.json")

# 1 (km/s)^2 / kpc = 10^6 / (3.085677581491367e19) m/s^2
KMS2_PER_KPC_TO_MS2 = 1e6 / 3.085677581491367e19
UPS_DISK = 0.5
UPS_BUL = 0.7


def parse_sparc_galaxies():
    galaxies = []
    for path in sorted(glob.glob(os.path.join(ROT_DIR, "*_rotmod.dat"))):
        name = os.path.basename(path).replace("_rotmod.dat", "")
        dist_mpc = None
        pts = []
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if not s:
                    continue
                if s.startswith("#"):
                    m = re.search(r"Distance\s*=\s*([0-9.]+)", s)
                    if m:
                        dist_mpc = float(m.group(1))
                    continue
                parts = s.split()
                if len(parts) < 6:
                    continue
                rad = float(parts[0])
                vobs = float(parts[1])
                errv = float(parts[2])
                vgas = float(parts[3])
                vdisk = float(parts[4])
                vbul = float(parts[5])
                if rad <= 0 or vobs <= 0:
                    continue
                vgas_sq = math.copysign(vgas * vgas, vgas)
                vbar_sq = max(0.0, vgas_sq + UPS_DISK * vdisk * vdisk + UPS_BUL * vbul * vbul)
                vbar = math.sqrt(vbar_sq)
                gbar = (vbar_sq / rad) * KMS2_PER_KPC_TO_MS2
                gobs = (vobs * vobs / rad) * KMS2_PER_KPC_TO_MS2
                pts.append({
                    "r": rad,
                    "vobs": vobs,
                    "errv": errv,
                    "vgas": vgas,
                    "vdisk": vdisk,
                    "vbul": vbul,
                    "vbar": vbar,
                    "gbar": gbar,
                    "gobs": gobs,
                })
        if pts:
            galaxies.append({
                "name": name,
                "distance_mpc": dist_mpc,
                "max_r": max(p["r"] for p in pts),
                "max_vobs": max(p["vobs"] for p in pts),
                "points": pts,
            })
    return galaxies


def v_rar(r, gbar, a0):
    if gbar <= 1e-18:
        return 0.0
    x = math.sqrt(gbar / a0)
    denom = -math.expm1(-x)
    gpred = gbar / denom if denom > 1e-12 else math.sqrt(gbar * a0)
    return math.sqrt(max(0.0, gpred * r / KMS2_PER_KPC_TO_MS2))


def v_power(r, gbar, gc, gamma):
    if gbar <= 1e-18:
        return 0.0
    gpred = gbar * (1.0 + (gc / gbar) ** gamma)
    return math.sqrt(max(0.0, gpred * r / KMS2_PER_KPC_TO_MS2))


def v_halo_iso(r, vbar, vinf, rc):
    u = r / max(rc, 0.05)
    vhalo_sq = max(0.0, vinf * vinf * (1.0 - math.atan(u) / u))
    return math.sqrt(vbar * vbar + vhalo_sq)


def eval_metrics(pairs):
    sq_errs = []
    abs_errs = []
    rel_errs = []
    chi2s = []
    for vobs, vpred, errv in pairs:
        diff = vpred - vobs
        sq_errs.append(diff * diff)
        abs_errs.append(abs(diff))
        if vobs > 5.0:
            rel_errs.append(100.0 * abs(diff) / vobs)
        sig = max(errv, 2.0)
        chi2s.append((diff / sig) ** 2)
    return {
        "rmse_kms": round(math.sqrt(sum(sq_errs) / len(sq_errs)), 2),
        "median_abs_err_kms": round(statistics.median(abs_errs), 2),
        "median_rel_err_pct": round(statistics.median(rel_errs), 2) if rel_errs else 0.0,
        "mean_chi2_red": round(sum(chi2s) / len(chi2s), 2),
    }


def optimize_rar_a0(all_pts):
    best_a0 = 1.2e-10
    best_sse = float("inf")
    # Grille logarithmique puis affinage fin autour du minimum
    for i in range(40, 260):
        a0 = i * 1e-12
        sse = 0.0
        for p in all_pts:
            vp = v_rar(p["r"], p["gbar"], a0)
            d = vp - p["vobs"]
            sse += d * d
        if sse < best_sse:
            best_sse = sse
            best_a0 = a0
    for step in (2e-13, 5e-14):
        center = best_a0
        for k in range(-10, 11):
            a0 = center + k * step
            if a0 <= 1e-12:
                continue
            sse = sum((v_rar(p["r"], p["gbar"], a0) - p["vobs"]) ** 2 for p in all_pts)
            if sse < best_sse:
                best_sse = sse
                best_a0 = a0
    return best_a0


def optimize_power_law(all_pts):
    best = (1.2e-10, 0.5)
    best_sse = float("inf")
    for gi in range(30, 81, 5):
        gamma = gi / 100.0
        for ci in range(4, 30, 2):
            gc = ci * 1e-11
            sse = sum((v_power(p["r"], p["gbar"], gc, gamma) - p["vobs"]) ** 2 for p in all_pts)
            if sse < best_sse:
                best_sse = sse
                best = (gc, gamma)
    # Affinage local
    c0, g0 = best
    for dg in (-0.04, -0.02, -0.01, 0.0, 0.01, 0.02, 0.04):
        gamma = max(0.1, g0 + dg)
        for mult in (0.85, 0.90, 0.95, 1.0, 1.05, 1.10, 1.15):
            gc = c0 * mult
            sse = sum((v_power(p["r"], p["gbar"], gc, gamma) - p["vobs"]) ** 2 for p in all_pts)
            if sse < best_sse:
                best_sse = sse
                best = (gc, gamma)
    return best


def fit_halo_galaxy(pts):
    vmax = max(p["vobs"] for p in pts)
    rmax = max(p["r"] for p in pts)
    best = (vmax, max(rmax * 0.2, 0.5))
    best_sse = float("inf")
    # Grille rapide 2D puis affinage
    v_grid = [vmax * f for f in (0.3, 0.5, 0.7, 0.85, 1.0, 1.15, 1.35)]
    rc_grid = [max(0.15, rmax * f) for f in (0.04, 0.1, 0.2, 0.35, 0.6, 1.0)]
    for vi in v_grid:
        for rc in rc_grid:
            sse = sum((v_halo_iso(p["r"], p["vbar"], vi, rc) - p["vobs"]) ** 2 for p in pts)
            if sse < best_sse:
                best_sse = sse
                best = (vi, rc)
    vi0, rc0 = best
    for dv in (-0.15, -0.08, -0.03, 0.0, 0.03, 0.08, 0.15):
        vi = max(0.0, vi0 * (1.0 + dv))
        for dr in (-0.3, -0.15, -0.05, 0.0, 0.05, 0.15, 0.3):
            rc = max(0.08, rc0 * (1.0 + dr))
            sse = sum((v_halo_iso(p["r"], p["vbar"], vi, rc) - p["vobs"]) ** 2 for p in pts)
            if sse < best_sse:
                best_sse = sse
                best = (vi, rc)
    return best


def main():
    galaxies = parse_sparc_galaxies()
    all_pts = [p for g in galaxies for p in g["points"]]

    best_a0 = optimize_rar_a0(all_pts)
    best_gc, best_gamma = optimize_power_law(all_pts)

    pairs_bar = []
    pairs_rar = []
    pairs_pow = []
    pairs_halo = []

    out_galaxies = []
    for g in galaxies:
        vinf, rc = fit_halo_galaxy(g["points"])
        g_pts = []
        g_bar_p, g_rar_p, g_pow_p, g_halo_p = [], [], [], []
        for p in g["points"]:
            vb = p["vbar"]
            vr = v_rar(p["r"], p["gbar"], best_a0)
            vp = v_power(p["r"], p["gbar"], best_gc, best_gamma)
            vh = v_halo_iso(p["r"], vb, vinf, rc)
            pairs_bar.append((p["vobs"], vb, p["errv"]))
            pairs_rar.append((p["vobs"], vr, p["errv"]))
            pairs_pow.append((p["vobs"], vp, p["errv"]))
            pairs_halo.append((p["vobs"], vh, p["errv"]))
            g_bar_p.append((p["vobs"], vb, p["errv"]))
            g_rar_p.append((p["vobs"], vr, p["errv"]))
            g_pow_p.append((p["vobs"], vp, p["errv"]))
            g_halo_p.append((p["vobs"], vh, p["errv"]))
            g_pts.append({
                "r": round(p["r"], 3),
                "vobs": round(p["vobs"], 2),
                "errv": round(p["errv"], 2),
                "vbar": round(vb, 2),
                "vrar": round(vr, 2),
                "vpow": round(vp, 2),
                "vhalo": round(vh, 2),
            })
        out_galaxies.append({
            "name": g["name"],
            "distance_mpc": g["distance_mpc"],
            "max_r": round(g["max_r"], 2),
            "max_vobs": round(g["max_vobs"], 1),
            "halo_vinf": round(vinf, 1),
            "halo_rc": round(rc, 2),
            "rmse_bar": eval_metrics(g_bar_p)["rmse_kms"],
            "rmse_rar": eval_metrics(g_rar_p)["rmse_kms"],
            "rmse_pow": eval_metrics(g_pow_p)["rmse_kms"],
            "rmse_halo": eval_metrics(g_halo_p)["rmse_kms"],
            "points": g_pts,
        })

    # Tri par richesse de points décroissante pour mettre en avant les plus belles courbes (NGC3198, NGC2403, etc.)
    out_galaxies.sort(key=lambda x: (-len(x["points"]), x["name"]))

    m_bar = eval_metrics(pairs_bar)
    m_rar = eval_metrics(pairs_rar)
    m_pow = eval_metrics(pairs_pow)
    m_halo = eval_metrics(pairs_halo)

    payload = {
        "meta": {
            "source": "SPARC Database — Lelli, McGaugh & Schombert (2016), https://astroweb.cwru.edu/SPARC/",
            "galaxies_count": len(out_galaxies),
            "points_count": len(all_pts),
            "ups_disk": UPS_DISK,
            "ups_bul": UPS_BUL,
        },
        "models_summary": {
            "baryons_only": {
                "label": "Matière visible seule (0 paramètre)",
                "params_count": 0,
                **m_bar,
            },
            "rar_a0_elastic": {
                "label": "Loi d'accélération / Vide élastique (1 constante universelle a0)",
                "params_count": 1,
                "a0_m_s2": best_a0,
                **m_rar,
            },
            "power_law_free": {
                "label": "Loi empirique libre en puissance (2 paramètres globaux)",
                "params_count": 2,
                "gc_m_s2": best_gc,
                "gamma": round(best_gamma, 4),
                **m_pow,
            },
            "halo_iso_per_galaxy": {
                "label": "Halo invisible sphérique ajusté par galaxie (350 paramètres)",
                "params_count": 2 * len(out_galaxies),
                **m_halo,
            },
        },
        "galaxies": out_galaxies,
    }

    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    print(f"OK : {len(out_galaxies)} galaxies SPARC ({len(all_pts)} mesures Doppler brutes) calculées.")
    print(f"  1) Matière visible seule (0 param)     : RMSE = {m_bar['rmse_kms']} km/s | Médiane err = {m_bar['median_rel_err_pct']} %")
    print(f"  2) Vide élastique RAR (1 param a0={best_a0:.3e} m/s^2) : RMSE = {m_rar['rmse_kms']} km/s | Médiane err = {m_rar['median_rel_err_pct']} %")
    print(f"  3) Loi puissance libre (2 params gc={best_gc:.2e}, g={best_gamma:.2f}) : RMSE = {m_pow['rmse_kms']} km/s | Médiane err = {m_pow['median_rel_err_pct']} %")
    print(f"  4) Halo sphérique par galaxie (350 p.) : RMSE = {m_halo['rmse_kms']} km/s | Médiane err = {m_halo['median_rel_err_pct']} %")


if __name__ == "__main__":
    main()
