#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Statistiques de parcimonie et de robustesse — SPARC (Lelli, McGaugh & Schombert 2016).

Produit sparc/statistiques_aic_bic.json :
  1. AIC / BIC des 4 modèles sur l'échantillon complet et 3 sous-échantillons filtrés
     par l'inclinaison et la qualité (colonnes Inc et Q du catalogue Lelli 2016).
  2. Résidus moyens par décile de log10(g_bar) pour chaque modèle.
  3. Validation hors échantillon : RAR en leave-one-galaxy-out (1 paramètre global)
     contre halo en 5 blocs radiaux par galaxie (2 paramètres par galaxie),
     plus le test d'extrapolation intérieur -> extérieur.
  4. Constat honnête sur l'Amas du Boulet (animation, pas ajustement).

Reproductible sur clone frais : télécharge automatiquement SPARC_Lelli2016c.mrt si absent.
"""

import argparse
import json
import math
import os
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "sparc"
MODELS = REPO_ROOT / "sparc" / "sparc_models.json"
MRT = DATA_DIR / "SPARC_Lelli2016c.mrt"
OUT = REPO_ROOT / "sparc" / "statistiques_aic_bic.json"

SPARC_MRT_URL = "https://astroweb.cwru.edu/SPARC/SPARC_Lelli2016c.mrt"
USER_AGENT = "OpenScience3DLab-SPARCPipeline/1.0 (+https://github.com/nemesiorel/open-science-3d-lab)"

KMS2_PER_KPC_TO_MS2 = 1e6 / 3.085677581491367e19
A0_MIN, A0_MAX, A0_STEP = 40e-12, 260e-12, 1e-12


def ensure_sparc_mrt(mrt_path: Path, download: bool = True, force: bool = False) -> Path:
    mrt_path = Path(mrt_path)
    if mrt_path.is_file() and mrt_path.stat().st_size > 1_000 and not force:
        return mrt_path
    if not download:
        raise FileNotFoundError(
            f"Fichier {mrt_path} absent (mode --no-download actif). "
            f"Relancez sans --no-download pour télécharger {SPARC_MRT_URL}."
        )
    mrt_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"[DL] {SPARC_MRT_URL} -> {mrt_path} ...")
    req = urllib.request.Request(SPARC_MRT_URL, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read()
    tmp = mrt_path.with_suffix(mrt_path.suffix + ".tmp")
    tmp.write_bytes(raw)
    os.replace(tmp, mrt_path)
    print(f"[OK] {mrt_path.name} ({len(raw):,} octets)")
    return mrt_path


def charger_catalogue(mrt_path: Path = MRT):
    inc, qual = {}, {}
    with open(mrt_path, encoding="utf-8", errors="ignore") as f:
        for ligne in f:
            p = ligne.split()
            if len(p) >= 18 and p[1].isdigit() and p[2].replace(".", "", 1).isdigit():
                try:
                    inc[p[0]] = float(p[5])
                    qual[p[0]] = int(p[17])
                except (ValueError, IndexError):
                    continue
    return inc, qual


def gbar(p):
    return (p["vbar"] * 1000.0) ** 2 / (p["r"] * 3.085677581491367e19)


def v_rar(r, gb, a0):
    if gb <= 1e-18:
        return 0.0
    x = math.sqrt(gb / a0)
    denom = -math.expm1(-x)
    gpred = gb / denom if denom > 1e-12 else math.sqrt(gb * a0)
    return math.sqrt(max(0.0, gpred * r / KMS2_PER_KPC_TO_MS2))


def v_power(r, gb, gc, gamma):
    if gb <= 1e-18:
        return 0.0
    gpred = gb * (1.0 + (gc / gb) ** gamma)
    return math.sqrt(max(0.0, gpred * r / KMS2_PER_KPC_TO_MS2))


def v_halo(r, vbar, vinf, rc):
    u = r / max(rc, 0.05)
    return math.sqrt(vbar * vbar + max(0.0, vinf * vinf * (1.0 - math.atan(u) / u)))


def points_de(galaxies):
    return [(g, p) for g in galaxies for p in g["points"]]


def fit_rar(gp):
    meilleur_a0, meilleur_sse = 1.2e-10, float("inf")
    a0 = A0_MIN
    while a0 <= A0_MAX + 1e-18:
        sse = sum((v_rar(p["r"], gbar(p), a0) - p["vobs"]) ** 2 for _, p in gp)
        if sse < meilleur_sse:
            meilleur_sse, meilleur_a0 = sse, a0
        a0 += A0_STEP
    for pas in (2e-13, 5e-14):
        centre = meilleur_a0
        for k in range(-10, 11):
            a0 = centre + k * pas
            if a0 <= 1e-12:
                continue
            sse = sum((v_rar(p["r"], gbar(p), a0) - p["vobs"]) ** 2 for _, p in gp)
            if sse < meilleur_sse:
                meilleur_sse, meilleur_a0 = sse, a0
    return meilleur_a0


def fit_power(gp):
    meilleur = (5.7e-11, 0.61)
    meilleur_sse = float("inf")
    for gi in range(40, 86, 5):
        gamma = gi / 100.0
        for mult in range(3, 13):
            gc = mult * 1e-11
            sse = sum((v_power(p["r"], gbar(p), gc, gamma) - p["vobs"]) ** 2 for _, p in gp)
            if sse < meilleur_sse:
                meilleur_sse, meilleur = sse, (gc, gamma)
    gc0, g0 = meilleur
    for dg in (-0.04, -0.02, -0.01, 0.0, 0.01, 0.02, 0.04):
        gamma = max(0.1, g0 + dg)
        for mult in (0.85, 0.90, 0.95, 1.0, 1.05, 1.10, 1.15):
            gc = gc0 * mult
            sse = sum((v_power(p["r"], gbar(p), gc, gamma) - p["vobs"]) ** 2 for _, p in gp)
            if sse < meilleur_sse:
                meilleur_sse, meilleur = sse, (gc, gamma)
    return meilleur


def fit_halo(points):
    vmax = max(p["vobs"] for p in points)
    rmax = max(p["r"] for p in points)
    meilleur = (vmax, max(rmax * 0.2, 0.5))
    meilleur_sse = float("inf")
    v_grid = [vmax * f for f in (0.3, 0.5, 0.7, 0.85, 1.0, 1.15, 1.35)]
    r_grid = [max(0.15, rmax * f) for f in (0.04, 0.1, 0.2, 0.35, 0.6, 1.0)]
    for vi in v_grid:
        for rc in r_grid:
            sse = sum((v_halo(p["r"], p["vbar"], vi, rc) - p["vobs"]) ** 2 for p in points)
            if sse < meilleur_sse:
                meilleur_sse, meilleur = sse, (vi, rc)
    vi0, rc0 = meilleur
    for dv in (-0.15, -0.08, -0.03, 0.0, 0.03, 0.08, 0.15):
        vi = max(0.0, vi0 * (1.0 + dv))
        for dr in (-0.3, -0.15, -0.05, 0.0, 0.05, 0.15, 0.3):
            rc = max(0.08, rc0 * (1.0 + dr))
            sse = sum((v_halo(p["r"], p["vbar"], vi, rc) - p["vobs"]) ** 2 for p in points)
            if sse < meilleur_sse:
                meilleur_sse, meilleur = sse, (vi, rc)
    return meilleur


def modeles_echantillon(galaxies, a0, gc, gamma):
    gp = points_de(galaxies)
    n = len(gp)
    sse = {"bar": 0.0, "rar": 0.0, "pow": 0.0, "halo": 0.0}
    for g, p in gp:
        d = p["vobs"] - p["vbar"]
        sse["bar"] += d * d
        d = p["vobs"] - v_rar(p["r"], gbar(p), a0)
        sse["rar"] += d * d
        d = p["vobs"] - v_power(p["r"], gbar(p), gc, gamma)
        sse["pow"] += d * d
        d = p["vobs"] - v_halo(p["r"], p["vbar"], g["halo_vinf"], g["halo_rc"])
        sse["halo"] += d * d
    k = {"bar": 0, "rar": 1, "pow": 2, "halo": 2 * len(galaxies)}
    labels = {
        "bar": "Matière visible seule",
        "rar": "Vide élastique / RAR (1 constante a0)",
        "pow": "Loi de puissance libre (2 paramètres globaux)",
        "halo": "Halo pseudo-isotherme par galaxie (2 paramètres × galaxie)",
    }
    lignes = []
    for cle in ("bar", "rar", "pow", "halo"):
        rss = sse[cle]
        rmse = math.sqrt(rss / n)
        aic = n * math.log(rss / n) + 2 * k[cle]
        bic = n * math.log(rss / n) + k[cle] * math.log(n)
        lignes.append({
            "key": cle, "label": labels[cle], "k": k[cle],
            "rmse_kms": round(rmse, 3), "rss": rss,
            "aic": aic, "bic": bic,
        })
    meilleur_bic = min(lignes, key=lambda x: x["bic"])
    meilleur_aic = min(lignes, key=lambda x: x["aic"])
    for ligne in lignes:
        ligne["delta_aic_vs_best"] = round(ligne["aic"] - meilleur_aic["aic"], 2)
        ligne["delta_bic_vs_best"] = round(ligne["bic"] - meilleur_bic["bic"], 2)
        ligne["aic"] = round(ligne["aic"], 2)
        ligne["bic"] = round(ligne["bic"], 2)
    rar = next(x for x in lignes if x["key"] == "rar")
    halo = next(x for x in lignes if x["key"] == "halo")
    ecart_bic = round(halo["bic"] - rar["bic"], 2)
    if ecart_bic < -10:
        verdict = "Le halo gagne de façon décisive (ΔBIC = %+.1f en sa faveur)." % (-ecart_bic)
    elif ecart_bic < 0:
        verdict = "Le halo gagne encore (ΔBIC = %+.1f), mais sans marge décisive." % (-ecart_bic)
    elif ecart_bic <= 10:
        verdict = "Les deux modèles sont statistiquement indiscernables (ΔBIC = %+.1f)." % ecart_bic
    else:
        verdict = "Le modèle à 1 paramètre gagne de façon décisive (ΔBIC = %+.1f)." % ecart_bic
    return {
        "n_points": n, "n_galaxies": len(galaxies),
        "a0_m_s2": a0, "gc_m_s2": gc, "gamma": round(gamma, 4),
        "models": lignes,
        "best_bic": meilleur_bic["key"], "best_aic": meilleur_aic["key"],
        "delta_bic_halo_minus_rar": ecart_bic,
        "verdict": verdict,
    }


def residus_deciles(galaxies, a0, gc, gamma):
    lignes = []
    for g in galaxies:
        for p in g["points"]:
            gb = gbar(p)
            if gb <= 0:
                continue
            lignes.append((
                math.log10(gb),
                p["vobs"] - p["vbar"],
                p["vobs"] - v_rar(p["r"], gb, a0),
                p["vobs"] - v_power(p["r"], gb, gc, gamma),
                p["vobs"] - v_halo(p["r"], p["vbar"], g["halo_vinf"], g["halo_rc"]),
            ))
    lignes.sort(key=lambda x: x[0])
    n = len(lignes)
    pas = n // 10
    deciles = []
    nuage = []
    stride = max(1, n // 600)
    for i in range(0, n, stride):
        c = lignes[i]
        nuage.append({
            "logg": round(c[0], 3),
            "d_rar": round(c[2], 2),
            "d_halo": round(c[4], 2),
        })
    for i in range(10):
        bloc = lignes[i * pas:(i + 1) * pas] if i < 9 else lignes[9 * pas:]
        if not bloc:
            continue
        deciles.append({
            "logg_moyen": round(sum(c[0] for c in bloc) / len(bloc), 3),
            "n": len(bloc),
            "residu_bar": round(sum(c[1] for c in bloc) / len(bloc), 3),
            "residu_rar": round(sum(c[2] for c in bloc) / len(bloc), 3),
            "residu_pow": round(sum(c[3] for c in bloc) / len(bloc), 3),
            "residu_halo": round(sum(c[4] for c in bloc) / len(bloc), 3),
        })
    return deciles, nuage


def rar_leave_one_galaxy_out(galaxies):
    grille = []
    a0 = A0_MIN
    while a0 <= A0_MAX + 1e-18:
        grille.append(a0)
        a0 += A0_STEP
    sse_par_galaxie = []
    for g in galaxies:
        ligne = []
        for a0 in grille:
            ligne.append(sum((v_rar(p["r"], gbar(p), a0) - p["vobs"]) ** 2 for p in g["points"]))
        sse_par_galaxie.append(ligne)
    total = [sum(gal[i] for gal in sse_par_galaxie) for i in range(len(grille))]
    idx_global = min(range(len(grille)), key=lambda i: total[i])
    sse_oos = 0.0
    n = 0
    for j, g in enumerate(galaxies):
        idx = min(range(len(grille)), key=lambda i: total[i] - sse_par_galaxie[j][i])
        sse_oos += sse_par_galaxie[j][idx]
        n += len(g["points"])
    return {
        "a0_global": grille[idx_global],
        "rmse_insample": round(math.sqrt(total[idx_global] / n), 3),
        "rmse_oos": round(math.sqrt(sse_oos / n), 3),
        "n_points": n,
    }


def halo_kfold(galaxies, plis=5):
    sse_oos = 0.0
    n = 0
    for g in galaxies:
        pts = sorted(g["points"], key=lambda p: p["r"])
        if len(pts) < plis + 2:
            continue
        for pli in range(plis):
            test = [p for i, p in enumerate(pts) if i % plis == pli]
            train = [p for i, p in enumerate(pts) if i % plis != pli]
            if not test or len(train) < 4:
                continue
            vinf, rc = fit_halo(train)
            sse_oos += sum((v_halo(p["r"], p["vbar"], vinf, rc) - p["vobs"]) ** 2 for p in test)
            n += len(test)
    return {
        "rmse_oos": round(math.sqrt(sse_oos / n), 3),
        "n_points": n,
        "plis": plis,
    }


def extrapolation_interieur_exterieur(galaxies):
    interieurs = []
    for g in galaxies:
        pts = sorted(g["points"], key=lambda p: p["r"])
        if len(pts) < 6:
            continue
        rmax = pts[-1]["r"]
        dedans = [p for p in pts if p["r"] <= 0.7 * rmax]
        dehors = [p for p in pts if p["r"] > 0.7 * rmax]
        if len(dedans) >= 3 and dehors:
            interieurs.append((g, dedans, dehors))
    gp = [(g, p) for g, dedans, _ in interieurs for p in dedans]
    a0 = fit_rar(gp)
    sse_in_rar = sse_out_rar = sse_in_halo = sse_out_halo = 0.0
    n_in = n_out = 0
    for g, dedans, dehors in interieurs:
        vinf, rc = fit_halo(dedans)
        for p in dedans:
            d = p["vobs"] - v_rar(p["r"], gbar(p), a0)
            sse_in_rar += d * d
            d = p["vobs"] - v_halo(p["r"], p["vbar"], vinf, rc)
            sse_in_halo += d * d
            n_in += 1
        for p in dehors:
            d = p["vobs"] - v_rar(p["r"], gbar(p), a0)
            sse_out_rar += d * d
            d = p["vobs"] - v_halo(p["r"], p["vbar"], vinf, rc)
            sse_out_halo += d * d
            n_out += 1
    return {
        "n_galaxies": len(interieurs), "n_points_interieurs": n_in, "n_points_exterieurs": n_out,
        "coupure": "r <= 0.7 rmax ajusté, r > 0.7 rmax prédit",
        "rmse_rar_interieur": round(math.sqrt(sse_in_rar / n_in), 3),
        "rmse_rar_exterieur": round(math.sqrt(sse_out_rar / n_out), 3),
        "rmse_halo_interieur": round(math.sqrt(sse_in_halo / n_in), 3),
        "rmse_halo_exterieur": round(math.sqrt(sse_out_halo / n_out), 3),
    }


def run_pipeline(models_path: Path = MODELS, mrt_path: Path = MRT, output_path: Path = OUT, download: bool = True, force: bool = False) -> dict:
    ensure_sparc_mrt(mrt_path, download=download, force=force)
    with open(models_path, encoding="utf-8") as f:
        data = json.load(f)
    galaxies = data["galaxies"]
    inc, qual = charger_catalogue(mrt_path)

    def filtre(imin, qmax):
        return [g for g in galaxies if inc.get(g["name"], 0) > imin and qual.get(g["name"], 3) <= qmax]

    echantillons = {
        "complet": galaxies,
        "inc45_q2": filtre(45, 2),
        "inc30": filtre(30, 3),
        "inc60": filtre(60, 3),
    }

    sorties = {}
    for nom, gals in echantillons.items():
        gp = points_de(gals)
        a0 = fit_rar(gp)
        gc, gamma = fit_power(gp)
        sorties[nom] = modeles_echantillon(gals, a0, gc, gamma)

    gp_complet = points_de(galaxies)
    a0_complet = sorties["complet"]["a0_m_s2"]
    gc_complet = sorties["complet"]["gc_m_s2"]
    gamma_complet = sorties["complet"]["gamma"]

    deciles, nuage = residus_deciles(galaxies, a0_complet, gc_complet, gamma_complet)
    loo = rar_leave_one_galaxy_out(galaxies)
    kfold = halo_kfold(galaxies)
    extrap = extrapolation_interieur_exterieur(galaxies)

    resume = {
        "meta": {
            "source": "SPARC — Lelli, McGaugh & Schombert (2016), https://astroweb.cwru.edu/SPARC/",
            "fichier_modeles": "sparc/sparc_models.json",
            "fichier_inclinaisons": "data/sparc/SPARC_Lelli2016c.mrt",
            "n_galaxies": len(galaxies),
            "n_points": len(gp_complet),
            "avertissement": (
                "AIC/BIC supposent une variance d'erreur commune et une même série de mesures. "
                "Le halo compte 2 paramètres par galaxie. Ces scores comparent l'ajustement, pas la vérité physique."
            ),
        },
        "echantillons": sorties,
        "residus_deciles": deciles,
        "residus_nuage": nuage,
        "validation": {
            "rar_leave_one_galaxy_out": loo,
            "halo_kfold_intra_galaxie": kfold,
            "extrapolation": extrap,
        },
        "amas_du_boulet": {
            "reproduit_quantitativement": False,
            "raison": (
                "L'onglet 3 est une animation pédagogique : updateBulletScene() déplace masse et gaz "
                "avec des séparations codées à la main. Aucune carte de lentille, aucun ajustement, aucun résidu."
            ),
            "prochaine_etape": "Charger les cartes de masse Clowe et al. (2006) et Bradač et al. (2006), puis ajuster le décalage.",
        },
    }

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = output_path.with_suffix(output_path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(resume, f, ensure_ascii=False, indent=1)
    os.replace(tmp, output_path)

    print("OK -> %s" % output_path)
    for nom, e in sorties.items():
        rar = next(x for x in e["models"] if x["key"] == "rar")
        halo = next(x for x in e["models"] if x["key"] == "halo")
        print("%-9s N=%4d  G=%3d  RAR RMSE=%6.2f BIC=%9.1f | Halo RMSE=%6.2f BIC=%9.1f | %s"
              % (nom, e["n_points"], e["n_galaxies"], rar["rmse_kms"], rar["bic"],
                 halo["rmse_kms"], halo["bic"], e["verdict"]))
    print("Hors échantillon : RAR LOO RMSE=%s (in-sample %s) | Halo 5-plis RMSE=%s"
          % (loo["rmse_oos"], loo["rmse_insample"], kfold["rmse_oos"]))
    print("Extrapolation 0.7 rmax : RAR ext=%s | Halo ext=%s km/s"
          % (extrap["rmse_rar_exterieur"], extrap["rmse_halo_exterieur"]))
    return resume


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Calculateur AIC/BIC, résidus et validation croisée SPARC")
    parser.add_argument("--models", type=Path, default=MODELS, help="Chemin de sparc_models.json")
    parser.add_argument("--mrt", type=Path, default=MRT, help="Chemin du catalogue SPARC_Lelli2016c.mrt")
    parser.add_argument("--output", type=Path, default=OUT, help="Chemin de statistiques_aic_bic.json")
    parser.add_argument("--no-download", action="store_true", help="Désactive le téléchargement automatique du fichier .mrt")
    parser.add_argument("--force", action="store_true", help="Force le retéléchargement de SPARC_Lelli2016c.mrt")
    args = parser.parse_args(argv)
    run_pipeline(
        models_path=args.models,
        mrt_path=args.mrt,
        output_path=args.output,
        download=not args.no_download,
        force=args.force,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
