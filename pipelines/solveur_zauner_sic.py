#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Solveur & Vérificateur Quantique — OQP #23 (IQOQI Vienna) : SIC-POVMs & Conjecture de Zauner.

Strictement mono-coeur (< 1.0 s), sans dépendance externe (Python pur math/cmath).
Implémente :
  1. L'opérateur unitaire canonique de Zauner U_Z d'ordre 3 (U_Z^3 = I) normalisant le groupe
     de Weyl-Heisenberg via F_Z = [[0, -1], [1, -1]] (Appleby 2005 / Scott-Grassl 2010).
  2. La décomposition en sous-espaces propres P_k = (I + w3^-k U_Z + w3^-2k U_Z^2) / 3
     pour réduire la dimension effective du problème (m <= floor((d+3)/3)).
  3. L'évaluation exacte du potentiel de trame quartique de Weyl-Heisenberg
     Phi_WH(psi) = sum_{p,q} |<psi | X^p Z^q | psi>|^4 >= 2d / (d + 1) (borne de Welch)
     et du résidu d'équiangularité | |<psi | D_{pq} | psi>|^2 - 1/(d+1) |.
  4. L'optimisation riemannienne Barzilai-Borwein + Armijo par gradient de Wirtinger analytique
     sur le sous-espace propre de Zauner (et comparaison honnête avec C^d complet).
"""
import argparse
import cmath
import json
import math
import os
import random
import sys
import time


def _valider_dimension(d):
    if not isinstance(d, int) or isinstance(d, bool) or d < 2:
        raise ValueError(f"La dimension d doit être un entier >= 2 (reçu: {d!r})")


def operateur_zauner(d):
    """Construit l'opérateur unitaire canonique de Zauner U_Z normalisé tel que U_Z^3 = I."""
    _valider_dimension(d)
    tau = -cmath.exp(1j * math.pi / d)
    inv_sqrt_d = 1.0 / math.sqrt(d)
    U = [[inv_sqrt_d * (tau ** (r * r + 2 * r * s)) for s in range(d)] for r in range(d)]
    # Ajuster la phase globale pour obtenir exactement U_Z^3 = I
    U2 = [[sum(U[i][m] * U[m][j] for m in range(d)) for j in range(d)] for i in range(d)]
    U3_00 = sum(U2[0][m] * U[m][0] for m in range(d))
    corr = cmath.exp(-1j * (cmath.phase(U3_00) / 3.0))
    return [[U[r][s] * corr for s in range(d)] for r in range(d)]


def verifier_operateur_zauner(d):
    """Vérifie numériquement U^H U = I et U^3 = I."""
    U = operateur_zauner(d)
    err_u = 0.0
    for i in range(d):
        for j in range(d):
            val = sum(U[m][i].conjugate() * U[m][j] for m in range(d))
            cible = 1.0 if i == j else 0.0
            err_u = max(err_u, abs(val - cible))
    U2 = [[sum(U[i][m] * U[m][j] for m in range(d)) for j in range(d)] for i in range(d)]
    U3 = [[sum(U2[i][m] * U[m][j] for m in range(d)) for j in range(d)] for i in range(d)]
    err_3 = max(abs(U3[i][j] - (1.0 if i == j else 0.0)) for i in range(d) for j in range(d))
    return {"dimension": d, "erreur_unitarite": err_u, "erreur_ordre3": err_3}


def bases_sous_espaces_zauner(d):
    """Retourne les bases orthonormées des 3 sous-espaces propres de U_Z (triés par dim décroissante)."""
    U = operateur_zauner(d)
    U2 = [[sum(U[i][m] * U[m][j] for m in range(d)) for j in range(d)] for i in range(d)]
    w3 = cmath.exp(2j * math.pi / 3.0)
    resultats = []
    for k in (0, 1, 2):
        lam = w3 ** k
        l1 = w3 ** (-k)
        l2 = w3 ** (-2 * k)
        P = [
            [((1.0 if i == j else 0.0) + l1 * U[i][j] + l2 * U2[i][j]) / 3.0 for j in range(d)]
            for i in range(d)
        ]
        base = []
        for col in range(d):
            v = [P[r][col] for r in range(d)]
            for b in base:
                dot = sum(b[r].conjugate() * v[r] for r in range(d))
                v = [v[r] - dot * b[r] for r in range(d)]
            nrm = math.sqrt(sum(abs(x) ** 2 for x in v))
            if nrm > 1e-7:
                base.append([x / nrm for x in v])
        if base:
            resultats.append((len(base), k, lam, base))
    # Priorite au sous-espace canonique lambda=1 s'il est de dimension >= ceil(d/3), sinon plus grand sous-espace
    resultats.sort(key=lambda item: (-item[0], item[1]))
    return resultats


def _normaliser(v):
    nrm2 = sum(abs(x) ** 2 for x in v)
    if nrm2 <= 1e-24 or not math.isfinite(nrm2):
        raise ValueError("Vecteur nul ou non fini")
    inv = 1.0 / math.sqrt(nrm2)
    return [x * inv for x in v]


def evaluer_fiduciaire(psi):
    """Calcule Phi_WH(psi), écart à la borne de Welch 2d/(d+1) et erreur d'équiangularité max."""
    if not psi or len(psi) < 2:
        raise ValueError("Vecteur fiduciaire de dimension < 2")
    d = len(psi)
    v = _normaliser(psi)
    w = cmath.exp(2j * math.pi / d)
    phi = 0.0
    max_eq = 0.0
    cible_ov2 = 1.0 / (d + 1.0)
    # Precalcul puissances de w
    wp = [w ** q for q in range(d)]
    for p in range(d):
        for q in range(d):
            ov = 0j
            for j in range(d):
                ov += v[(j + p) % d].conjugate() * wp[(q * j) % d] * v[j]
            ov2 = ov.real * ov.real + ov.imag * ov.imag
            phi += ov2 * ov2
            if p != 0 or q != 0:
                err = abs(ov2 - cible_ov2)
                if err > max_eq:
                    max_eq = err
    borne_welch = 2.0 * d / (d + 1.0)
    return {
        "dimension": d,
        "phi_wh": phi,
        "borne_welch": borne_welch,
        "gap_welch": phi - borne_welch,
        "erreur_equiangularite": max_eq,
    }


def _phi_et_grad_z(v, wp_table):
    """Retourne (Phi_WH, gradient de Wirtinger par rapport à v*)."""
    d = len(v)
    phi = 0.0
    gz = [0j] * d
    for p in range(d):
        vp = [v[(j + p) % d] for j in range(d)]
        for q in range(d):
            row = wp_table[q]
            row_inv = wp_table[(d - q) % d]
            s = 0j
            for j in range(d):
                s += vp[j].conjugate() * row[j] * v[j]
            s2 = s.real * s.real + s.imag * s.imag
            phi += s2 * s2
            if s2 > 0.0:
                sc = 2.0 * s2 * s.conjugate()
                s_ = 2.0 * s2 * s
                for j in range(d):
                    gz[(j + p) % d] += sc * row[j] * v[j]
                    gz[j] += s_ * row_inv[j] * vp[j]
    return phi, gz


def _phi_seul_z(v, wp_table):
    d = len(v)
    phi = 0.0
    for p in range(d):
        vp = [v[(j + p) % d] for j in range(d)]
        for q in range(d):
            row = wp_table[q]
            s = 0j
            for j in range(d):
                s += vp[j].conjugate() * row[j] * v[j]
            s2 = s.real * s.real + s.imag * s.imag
            phi += s2 * s2
    return phi


def _optimiser_dans_base(d, base, rng, deadline, cible_phi):
    """Descente riemannienne Barzilai-Borwein + Armijo dans le sous-espace généré par base (colonnes orthonormées)."""
    m = len(base)
    w = cmath.exp(2j * math.pi / d)
    wp_table = [[w ** ((q * j) % d) for j in range(d)] for q in range(d)]

    def proj_v(c):
        return [sum(base[a][r] * c[a] for a in range(m)) for r in range(d)]

    # Cas trivial m == 1 : point fixe exact sans itération
    if m == 1:
        v = _normaliser(base[0])
        phi = _phi_seul_z(v, wp_table)
        return phi, v

    meilleur_phi = 1e18
    meilleur_v = None

    while time.monotonic() < deadline:
        c = _normaliser([complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(m)])
        v = proj_v(c)
        phi, gz = _phi_et_grad_z(v, wp_table)
        gc = [sum(base[a][r].conjugate() * gz[r] for r in range(d)) for a in range(m)]
        radial = sum(c[a].conjugate() * gc[a] for a in range(m)).real
        g = [gc[a] - radial * c[a] for a in range(m)]
        gn2 = sum(abs(x) ** 2 for x in g)

        alpha = 0.08
        for it in range(600):
            if phi - cible_phi < 1e-14 or gn2 < 1e-26 or time.monotonic() >= deadline:
                break
            # Recherche linéaire Armijo le long de la rétraction sur la sphère
            step = alpha
            accepte = False
            c_old, g_old, phi_old = c, g, phi
            for _ in range(20):
                cand = [c[a] - step * g[a] for a in range(m)]
                nrm = math.sqrt(sum(abs(x) ** 2 for x in cand))
                if nrm <= 1e-15:
                    step *= 0.5
                    continue
                cand = [x / nrm for x in cand]
                v_cand = proj_v(cand)
                phi_cand = _phi_seul_z(v_cand, wp_table)
                if phi_cand <= phi_old - 1e-4 * step * gn2:
                    c = cand
                    v = v_cand
                    accepte = True
                    break
                step *= 0.5
            if not accepte:
                break
            phi, gz = _phi_et_grad_z(v, wp_table)
            gc = [sum(base[a][r].conjugate() * gz[r] for r in range(d)) for a in range(m)]
            radial = sum(c[a].conjugate() * gc[a] for a in range(m)).real
            g = [gc[a] - radial * c[a] for a in range(m)]
            gn2 = sum(abs(x) ** 2 for x in g)
            # Pas de Barzilai-Borwein
            s_diff = [c[a] - c_old[a] for a in range(m)]
            y_diff = [g[a] - g_old[a] for a in range(m)]
            sy = sum((s_diff[a].conjugate() * y_diff[a]).real for a in range(m))
            if sy > 1e-22:
                ss = sum(abs(x) ** 2 for x in s_diff)
                alpha = min(max(ss / sy, 1e-5), 1.0)
            else:
                alpha = 0.08

        if phi < meilleur_phi:
            meilleur_phi = phi
            meilleur_v = v
        if meilleur_phi - cible_phi < 1e-13:
            break

    return meilleur_phi, meilleur_v


def chercher_fiduciaire_zauner(d, budget_s=0.8, graine=2026):
    """Cherche un vecteur fiduciaire SIC-POVM dans le sous-espace propre de Zauner (<= budget_s)."""
    _valider_dimension(d)
    if budget_s <= 0.0 or budget_s > 2.0:
        raise ValueError("Budget hors garde mono-coeur quantique (0 < budget_s <= 2.0 s)")
    t0 = time.monotonic()
    cible_phi = 2.0 * d / (d + 1.0)
    U = operateur_zauner(d)
    espaces = bases_sous_espaces_zauner(d)
    rng = random.Random(graine)

    meilleur = None
    # Essayer d'abord le sous-espace principal de plus grande dimension (symétrie canonique de Zauner)
    n_esp = len(espaces)
    for idx, (dim_m, k, lam, base) in enumerate(espaces):
        reste = (t0 + budget_s) - time.monotonic()
        if reste <= 0.01:
            break
        part = reste * (0.75 if idx == 0 and n_esp > 1 else 1.0)
        phi, v = _optimiser_dans_base(d, base, rng, time.monotonic() + part, cible_phi)
        if v is None:
            continue
        rep = evaluer_fiduciaire(v)
        # Résidu de vecteur propre ||U_z v - lam v||
        Uv = [sum(U[r][s] * v[s] for s in range(d)) for r in range(d)]
        ov_lam = sum(v[r].conjugate() * Uv[r] for r in range(d))
        residu_eig = math.sqrt(sum(abs(Uv[r] - ov_lam * v[r]) ** 2 for r in range(d)))
        cand = {
            **rep,
            "vecteur": v,
            "dim_zauner": dim_m,
            "sous_espace_k": k,
            "residu_propre_zauner": residu_eig,
            "temps_s": time.monotonic() - t0,
        }
        if meilleur is None or cand["phi_wh"] < meilleur["phi_wh"]:
            meilleur = cand
        if meilleur["gap_welch"] < 1e-10 and meilleur["erreur_equiangularite"] < 1e-6:
            break

    meilleur["temps_s"] = time.monotonic() - t0
    return meilleur


def comparer_zauner_vs_complet(d, budget_s=0.35, graine=99):
    """Compare équitablement (à budget temps identique) la convergence Zauner vs C^d complet."""
    _valider_dimension(d)
    t0 = time.monotonic()
    res_z = chercher_fiduciaire_zauner(d, budget_s=budget_s, graine=graine)
    t_z = time.monotonic() - t0

    t1 = time.monotonic()
    cible_phi = 2.0 * d / (d + 1.0)
    base_identite = [[1.0 + 0j if i == j else 0j for j in range(d)] for i in range(d)]
    rng = random.Random(graine + 1000)
    phi_c, v_c = _optimiser_dans_base(d, base_identite, rng, t1 + budget_s, cible_phi)
    t_c = time.monotonic() - t1

    return {
        "dimension": d,
        "dim_zauner": res_z["dim_zauner"],
        "dim_complet": d,
        "gap_zauner": res_z["gap_welch"],
        "gap_complet": (phi_c - cible_phi) if v_c is not None else 1e9,
        "eq_zauner": res_z["erreur_equiangularite"],
        "temps_zauner_s": t_z,
        "temps_complet_s": t_c,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Benchmark OQP #23 Zauner SIC-POVM (1 cœur, < 1 s/dimension)")
    parser.add_argument("--dims", type=int, nargs="+", default=[2, 3, 4, 5, 6, 7, 8], help="Dimensions d à tester")
    parser.add_argument("--budget", type=float, default=0.8, help="Budget temps max par dimension en secondes (<= 2.0)")
    parser.add_argument("--json-out", default=None, help="Fichier JSON optionnel pour exporter les métriques")
    args = parser.parse_args(argv)

    print("=== BENCHMARK OQP #23 ZAUNER SIC-POVM (1 COEUR, < 1.0s PAR DIMENSION) ===")
    summary = []
    for d in args.dims:
        res = chercher_fiduciaire_zauner(d, budget_s=args.budget, graine=2026 + d)
        print(
            f"  d={d} | dim_Zauner={res['dim_zauner']}/{d} | Phi_WH={res['phi_wh']:.10f} "
            f"(Welch={res['borne_welch']:.10f}, gap={res['gap_welch']:.2e}) | "
            f"eq_err={res['erreur_equiangularite']:.2e} | eig_res={res['residu_propre_zauner']:.1e} | "
            f"dt={res['temps_s']:.3f}s"
        )
        summary.append({k: v for k, v in res.items() if k != "vecteur"})
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
