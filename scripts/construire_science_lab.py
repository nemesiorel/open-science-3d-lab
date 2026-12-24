#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vérificateur et assembleur statique autonome pour open-science-3d-lab.

100 % chemins relatifs à la racine du dépôt (fonctionne sur un clone frais sans aucune
dépendance vers une machine locale ou un projet externe).

Usage :
  python3 scripts/construire_science_lab.py --check-only
  python3 scripts/construire_science_lab.py --stage-dir dist
  python3 scripts/construire_science_lab.py --run-pipelines --stage-dir dist
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_PUBLIC_FILES = [
    "CNAME",
    ".nojekyll",
    "LICENSE",
    "SOURCES.md",
    "THIRD_PARTY_LICENSES.md",
    "README.md",
    "favicon.svg",
    "index.html",
    "app.js",
    "vendor/three.module.js",
    "terre/index.html",
    "terre/terre_catalogue.json",
    "terre/assets/earth_atmos_2048.jpg",
    "terre/assets/earth_clouds_1024.png",
    "terre/assets/earth_normal_2048.jpg",
    "terre/assets/earth_specular_2048.jpg",
    "soleil/index.html",
    "sparc/index.html",
    "sparc/sparc_models.json",
    "sparc/statistiques_aic_bic.json",
    "sparc/hypotheses_h1_h7.json",
    "elements/index.html",
    "elements/elements_catalogue.json",
    "pipelines/calcul_sparc_zero_dogme.py",
    "pipelines/calcul_aic_bic_residus.py",
    "pipelines/calcul_hypotheses_h1_h7.py",
    "pipelines/calcul_observatoire_terre.py",
    "pipelines/generer_catalogue_elements.py",
    "pipelines/solveur_zauner_sic.py",
    "pipelines/run_all.py",
]

JSON_FILES = [
    "terre/terre_catalogue.json",
    "sparc/sparc_models.json",
    "sparc/statistiques_aic_bic.json",
    "sparc/hypotheses_h1_h7.json",
    "elements/elements_catalogue.json",
]


def verifier_depot(root: Path = REPO_ROOT) -> list[str]:
    erreurs: list[str] = []
    for rel in REQUIRED_PUBLIC_FILES:
        p = root / rel
        if not p.is_file():
            erreurs.append(f"Fichier requis manquant : {rel}")
        elif rel != ".nojekyll" and p.stat().st_size == 0:
            erreurs.append(f"Fichier vide : {rel}")

    cname = root / "CNAME"
    if cname.is_file() and cname.read_text(encoding="utf-8").strip() != "science.matourdecontrole.fr":
        erreurs.append(f"CNAME inattendu : {cname.read_text(encoding='utf-8').strip()!r}")

    for rel in JSON_FILES:
        p = root / rel
        if p.is_file():
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                erreurs.append(f"JSON invalide ({rel}) : {exc}")
    return erreurs


def assembler_distribution(stage_dir: Path, root: Path = REPO_ROOT) -> Path:
    stage_dir = Path(stage_dir).resolve()
    if stage_dir == root.resolve():
        raise ValueError("--stage-dir ne peut pas pointer sur la racine du dépôt lui-même")
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    for rel in REQUIRED_PUBLIC_FILES:
        src = root / rel
        dst = stage_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return stage_dir


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Vérificateur et assembleur statique Open Science 3D Lab")
    parser.add_argument("--check-only", action="store_true", help="Vérifie l'intégrité du dépôt sans assembler dist/")
    parser.add_argument("--run-pipelines", action="store_true", help="Exécute pipelines/run_all.py avant vérification")
    parser.add_argument("--offline", action="store_true", help="Passe --offline à pipelines/run_all.py")
    parser.add_argument("--stage-dir", type=Path, default=None, help="Assemble le site public dans ce dossier cible")
    args = parser.parse_args(argv)

    if args.run_pipelines:
        cmd = [sys.executable, str(REPO_ROOT / "pipelines" / "run_all.py")]
        if args.offline:
            cmd.append("--offline")
        res = subprocess.run(cmd, cwd=str(REPO_ROOT), check=False)
        if res.returncode != 0:
            return res.returncode

    erreurs = verifier_depot(REPO_ROOT)
    if erreurs:
        for e in erreurs:
            print(f"[ERREUR] {e}", file=sys.stderr)
        return 1
    print(f"[OK] Intégrité validée ({len(REQUIRED_PUBLIC_FILES)} fichiers publics, {len(JSON_FILES)} JSON valides).")

    if args.stage_dir is not None and not args.check_only:
        out = assembler_distribution(args.stage_dir, REPO_ROOT)
        print(f"[OK] Distribution statique assemblée dans {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
