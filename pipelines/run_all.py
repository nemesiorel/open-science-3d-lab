#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Orchestrateur unique des pipelines reproductibles d'open-science-3d-lab.

Fonctionne sur un clone frais avec zéro dépendance externe (Python 3.10+ stdlib).
Tous les chemins sont résolus par rapport à la racine du dépôt.

Modes :
  - Par défaut (`python3 pipelines/run_all.py`) :
      1. Génère le catalogue des 118 éléments IUPAC (déterministe, hors-ligne)
      2. Télécharge les archives SPARC officielles (si absentes) et calcule sparc_models.json
      3. Télécharge SPARC_Lelli2016c.mrt (si absent) et calcule statistiques_aic_bic.json
      4. Valide terre/terre_catalogue.json (ou le régénère depuis USGS/NOAA avec --with-earth-download)
      5. Calcule les résultats unifiés H1–H7 (sparc/hypotheses_h1_h7.json)
      6. Exécute le benchmark Zauner SIC-POVM (d = 2..8)
  - Hors-ligne (`python3 pipelines/run_all.py --offline`) :
      Zéro appel réseau : régénère Éléments + H1–H7 + Zauner et valide Terre & SPARC versionnés.
  - Sortie isolée (`--output-dir /tmp/test-out`) :
      Écrit toutes les sorties dans un dossier cible sans modifier les fichiers suivis par Git.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PIPELINES_DIR = REPO_ROOT / "pipelines"


def _run(cmd: list[str], label: str) -> None:
    print(f"\n=== [{label}] ===")
    print("$", " ".join(cmd))
    res = subprocess.run(cmd, cwd=str(REPO_ROOT), check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Échec étape '{label}' (code {res.returncode})")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Orchestrateur reproductible Open Science 3D Lab")
    parser.add_argument("--offline", action="store_true", help="N'effectue aucun téléchargement réseau")
    parser.add_argument(
        "--with-earth-download",
        action="store_true",
        help="Télécharge aussi les archives USGS/NOAA (1995–2026) pour reconstruire terre_catalogue.json",
    )
    parser.add_argument("--data-dir", type=Path, default=REPO_ROOT / "data", help="Dossier racine de cache des archives brutes")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Dossier cible optionnel pour isoler les fichiers JSON générés sans modifier le dépôt",
    )
    args = parser.parse_args(argv)

    if args.output_dir is not None:
        out_root = Path(args.output_dir).resolve()
        out_elements = out_root / "elements" / "elements_catalogue.json"
        out_sparc_models = out_root / "sparc" / "sparc_models.json"
        out_sparc_stats = out_root / "sparc" / "statistiques_aic_bic.json"
        out_h1_h7 = out_root / "sparc" / "hypotheses_h1_h7.json"
        out_terre = out_root / "terre" / "terre_catalogue.json"
        out_zauner = out_root / "zauner_benchmark.json"
    else:
        out_elements = REPO_ROOT / "elements" / "elements_catalogue.json"
        out_sparc_models = REPO_ROOT / "sparc" / "sparc_models.json"
        out_sparc_stats = REPO_ROOT / "sparc" / "statistiques_aic_bic.json"
        out_h1_h7 = REPO_ROOT / "sparc" / "hypotheses_h1_h7.json"
        out_terre = REPO_ROOT / "terre" / "terre_catalogue.json"
        out_zauner = None

    sparc_data_dir = Path(args.data_dir) / "sparc"
    terre_data_dir = Path(args.data_dir) / "terre"

    # 1. Éléments IUPAC (100% déterministe, hors-ligne)
    _run(
        [sys.executable, str(PIPELINES_DIR / "generer_catalogue_elements.py"), "--output", str(out_elements)],
        "1/6 Éléments IUPAC (118 éléments, 45 réactions)",
    )

    # 2. Terre 3D : reconstruction complète si --with-earth-download, sinon validation du catalogue versionné
    if args.with_earth_download and not args.offline:
        _run(
            [
                sys.executable,
                str(PIPELINES_DIR / "calcul_observatoire_terre.py"),
                "--data-dir", str(terre_data_dir),
                "--output", str(out_terre),
            ],
            "2/6 Observatoire Terre 3D (USGS + NOAA 1995–2026)",
        )
        terre_input = out_terre
    else:
        terre_input = REPO_ROOT / "terre" / "terre_catalogue.json"
        _run(
            [
                sys.executable,
                str(PIPELINES_DIR / "calcul_observatoire_terre.py"),
                "--verify-only",
                "--output", str(terre_input),
            ],
            "2/6 Validation catalogue Terre 3D (1995–2026)",
        )

    # 3 & 4. SPARC (175 galaxies) + AIC/BIC
    has_local_rotmod = bool(list((sparc_data_dir / "rotmod").glob("*_rotmod.dat")))
    has_local_mrt = (sparc_data_dir / "SPARC_Lelli2016c.mrt").is_file()
    if not args.offline or (has_local_rotmod and has_local_mrt):
        sparc_flags = ["--no-download"] if args.offline else []
        _run(
            [
                sys.executable,
                str(PIPELINES_DIR / "calcul_sparc_zero_dogme.py"),
                "--data-dir", str(sparc_data_dir),
                "--output", str(out_sparc_models),
                *sparc_flags,
            ],
            "3/6 SPARC 175 galaxies (modèles baryons / RAR / puissance / halo)",
        )
        _run(
            [
                sys.executable,
                str(PIPELINES_DIR / "calcul_aic_bic_residus.py"),
                "--models", str(out_sparc_models),
                "--mrt", str(sparc_data_dir / "SPARC_Lelli2016c.mrt"),
                "--output", str(out_sparc_stats),
                *sparc_flags,
            ],
            "4/6 SPARC statistiques AIC/BIC, résidus et validation croisée",
        )
        sparc_input = out_sparc_models
    else:
        sparc_input = REPO_ROOT / "sparc" / "sparc_models.json"
        print("\n=== [3-4/6 SPARC hors-ligne : vérification des sorties versionnées] ===")
        models = json.loads(sparc_input.read_text(encoding="utf-8"))
        stats = json.loads((REPO_ROOT / "sparc" / "statistiques_aic_bic.json").read_text(encoding="utf-8"))
        assert models["meta"]["galaxies_count"] == 175, "Nombre de galaxies SPARC inattendu"
        assert models["meta"]["points_count"] == 3391, "Nombre de points SPARC inattendu"
        assert stats["meta"]["n_galaxies"] == 175, "Nombre de galaxies AIC/BIC inattendu"
        print("[OK] sparc_models.json (175 galaxies, 3 391 points) et statistiques_aic_bic.json valides.")

    # 5. Hypothèses H1–H7
    _run(
        [
            sys.executable,
            str(PIPELINES_DIR / "calcul_hypotheses_h1_h7.py"),
            "--terre", str(terre_input),
            "--sparc", str(sparc_input),
            "--output", str(out_h1_h7),
        ],
        "5/6 Hypothèses scientifiques H1–H7",
    )

    # 6. Solveur Zauner SIC-POVM (OQP #23)
    zauner_cmd = [sys.executable, str(PIPELINES_DIR / "solveur_zauner_sic.py"), "--dims", "2", "3", "4", "5", "6", "7", "8", "--budget", "0.5"]
    if out_zauner is not None:
        zauner_cmd += ["--json-out", str(out_zauner)]
    _run(zauner_cmd, "6/6 Solveur quantique Zauner SIC-POVM (d = 2..8)")

    print("\n[OK] Tous les pipelines reproductibles ont réussi.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
