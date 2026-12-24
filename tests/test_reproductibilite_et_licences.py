#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Banc TDD de reproductibilité sur clone frais, chemins relatifs, sources et licences
pour open-science-3d-lab.

Vérifie mécaniquement :
- Présence et contenu vérifiable de LICENSE (MIT), SOURCES.md, THIRD_PARTY_LICENSES.md,
  .gitignore, Makefile, pyproject.toml, run_tests.py, pipelines/run_all.py
- Zéro chemin absolu machine (/home/orel, /home/arthur, cockpit-generique, oqp-zauner)
- Zéro marqueur interne / reliquat (ArgonNemesis, SIG-NOMINOMI, [NON SOURCÉ], fotsopatrick, codex-sciences)
- Zéro fichier parasite suivi (__pycache__, *.pyc, avatar-test.html, elements/avatar.glb)
- Exécution autonome des pipelines en chemins relatifs sur dossier temporaire (sans réseau ni cache machine)
- Validation mathématique du solveur Zauner, des modèles SPARC, de H1-H7, des 118 éléments et du catalogue Terre
- Assemblage autonome via scripts/construire_science_lab.py --check-only et --stage-dir
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class TestReproductibiliteEtLicences(unittest.TestCase):
    def test_01_fichiers_gouvernance_licences_et_entree_unique(self):
        requis = [
            "LICENSE",
            "SOURCES.md",
            "THIRD_PARTY_LICENSES.md",
            "README.md",
            ".gitignore",
            "Makefile",
            "pyproject.toml",
            "run_tests.py",
            "pipelines/run_all.py",
            "scripts/construire_science_lab.py",
        ]
        for rel in requis:
            p = ROOT / rel
            self.assertTrue(p.is_file(), f"Fichier requis manquant : {rel}")
            self.assertGreater(p.stat().st_size, 40, f"Fichier vide : {rel}")

        lic = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", lic)
        self.assertIn("Patrick Kamdem Fotso", lic)

        tpl = (ROOT / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")
        for attendu in ("Three.js", "169", "MIT", "earth_atmos_2048.jpg", "NASA"):
            self.assertIn(attendu, tpl, f"Attribution tiers manquante : {attendu}")

        sources = (ROOT / "SOURCES.md").read_text(encoding="utf-8")
        for attendu in (
            "USGS",
            "IBTrACS",
            "SPC",
            "Natural Earth",
            "SPARC",
            "Lelli",
            "astroweb.cwru.edu/SPARC",
            "IUPAC",
            "Zauner",
            "Public Domain",
        ):
            self.assertIn(attendu, sources, f"Source primaire manquante dans SOURCES.md : {attendu}")

    def test_02_zero_chemin_absolu_ni_reliquat_interne(self):
        # Motifs construits dynamiquement pour ne pas déclencher le contrôle sur ce fichier de test
        interdits = [
            "/" + "home/orel",
            "/" + "home/arthur",
            "cockpit-" + "generique",
            "oqp-" + "zauner",
            "Argon" + "Nemesis",
            "SIG-" + "NOMINOMI",
            "[NON " + "SOURCÉ]",
            "fotso" + "patrick",
            "codex-" + "sciences",
            "127.0.0.1:879",
            "ghp" + "_",
        ]
        extensions = {".py", ".html", ".js", ".md", ".toml", ".txt", ".json"}
        cibles = []
        for path in ROOT.rglob("*"):
            if ".git" in path.parts or "data" in path.parts or "__pycache__" in path.parts:
                continue
            if not path.is_file():
                continue
            if path.name in ("test_site_statique.py", "test_reproductibilite_et_licences.py"):
                continue
            if path.suffix.lower() in extensions or path.name in ("Makefile", "LICENSE", "CNAME"):
                # Ignorer vendor/three.module.js (tiers minifié) et les gros JSON de données brutes
                if "vendor" in path.parts or path.stat().st_size > 400_000:
                    continue
                cibles.append(path)

        fautes = []
        for p in sorted(cibles):
            txt = p.read_text(encoding="utf-8", errors="ignore")
            rel = p.relative_to(ROOT)
            for motif in interdits:
                if motif in txt:
                    fautes.append(f"{rel}: contient '{motif}'")
        self.assertEqual(fautes, [], "Chemins absolus ou reliquats internes détectés :\n" + "\n".join(fautes))

    def test_03_zero_fichier_parasite_ou_binaire_inutilise(self):
        interdits = [
            "avatar-test.html",
            "elements/avatar.glb",
            "vendor/GLTFLoader.js",
            "vendor/BufferGeometryUtils.js",
            "pipelines/elements_catalogue.json",
            "pipelines/terre_catalogue.json",
        ]
        for rel in interdits:
            self.assertFalse((ROOT / rel).exists(), f"Fichier parasite ou inutilisé encore présent : {rel}")

        # Aucun .pyc ne doit être suivi par Git
        out = subprocess.check_output(["git", "-C", str(ROOT), "ls-files"], text=True)
        tracked_pyc = [ln for ln in out.splitlines() if "__pycache__" in ln or ln.endswith(".pyc")]
        self.assertEqual(tracked_pyc, [], f"Fichiers __pycache__ suivis par Git : {tracked_pyc}")

    def test_04_liens_github_et_chemins_relatifs_pipelines(self):
        hub = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("https://github.com/nemesiorel/open-science-3d-lab", hub)

        # Vérifier que les constantes par défaut des pipelines pointent vers les bons sous-dossiers du dépôt
        mod_el = _load_module("gen_el_chk", "pipelines/generer_catalogue_elements.py")
        self.assertEqual(Path(mod_el.OUT_PATH).resolve(), (ROOT / "elements" / "elements_catalogue.json").resolve())

        mod_te = _load_module("calc_te_chk", "pipelines/calcul_observatoire_terre.py")
        self.assertEqual(Path(mod_te.OUT_JSON).resolve(), (ROOT / "terre" / "terre_catalogue.json").resolve())

        mod_sp = _load_module("calc_sp_chk", "pipelines/calcul_sparc_zero_dogme.py")
        self.assertEqual(Path(mod_sp.JSON_OUT).resolve(), (ROOT / "sparc" / "sparc_models.json").resolve())

        mod_ab = _load_module("calc_ab_chk", "pipelines/calcul_aic_bic_residus.py")
        self.assertEqual(Path(mod_ab.OUT).resolve(), (ROOT / "sparc" / "statistiques_aic_bic.json").resolve())

        mod_h = _load_module("calc_h_chk", "pipelines/calcul_hypotheses_h1_h7.py")
        self.assertEqual(Path(mod_h.OUT_JSON).resolve(), (ROOT / "sparc" / "hypotheses_h1_h7.json").resolve())

    def test_05_execution_reproductible_elements_et_h1_h7_hors_ligne(self):
        with tempfile.TemporaryDirectory(prefix="os3d-tdd-") as tmp:
            tmp_path = Path(tmp)

            # 1. Pipeline Éléments (118 éléments, 45 réactions)
            out_el = tmp_path / "elements_catalogue.json"
            r_el = subprocess.run(
                [sys.executable, str(ROOT / "pipelines" / "generer_catalogue_elements.py"), "--output", str(out_el)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_el.returncode, 0, f"Échec generer_catalogue_elements.py:\n{r_el.stdout}\n{r_el.stderr}")
            cat = json.loads(out_el.read_text(encoding="utf-8"))
            self.assertEqual(cat["nb_elements"], 118)
            self.assertEqual(cat["nb_reactions"], 45)
            self.assertEqual(len(cat["elements"]), 118)

            # 2. Pipeline H1-H7 à partir des catalogues versionnés
            out_h = tmp_path / "hypotheses_h1_h7.json"
            r_h = subprocess.run(
                [
                    sys.executable, str(ROOT / "pipelines" / "calcul_hypotheses_h1_h7.py"),
                    "--terre", str(ROOT / "terre" / "terre_catalogue.json"),
                    "--sparc", str(ROOT / "sparc" / "sparc_models.json"),
                    "--output", str(out_h),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_h.returncode, 0, f"Échec calcul_hypotheses_h1_h7.py:\n{r_h.stdout}\n{r_h.stderr}")
            hdata = json.loads(out_h.read_text(encoding="utf-8"))
            for key in ("H1", "H2", "H3", "H4", "H5", "H6", "H7"):
                self.assertIn(key, hdata)
            self.assertEqual(hdata["H2"]["galaxies_analyzed"], 174)
            self.assertEqual(hdata["H6"]["sites_count"], 7)

            # 3. Validation catalogue Terre hors-ligne
            r_te = subprocess.run(
                [
                    sys.executable, str(ROOT / "pipelines" / "calcul_observatoire_terre.py"),
                    "--verify-only", "--output", str(ROOT / "terre" / "terre_catalogue.json"),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_te.returncode, 0, f"Échec calcul_observatoire_terre.py --verify-only:\n{r_te.stdout}\n{r_te.stderr}")

    def test_06_solveur_zauner_et_garde_sparc_vide(self):
        # 1. Solveur Zauner SIC-POVM (unitaire d'ordre 3 + fiduciel d=3 exact)
        mod_z = _load_module("zauner_tdd", "pipelines/solveur_zauner_sic.py")
        for d in (2, 3, 4):
            chk = mod_z.verifier_operateur_zauner(d)
            self.assertLess(chk["erreur_unitarite"], 1e-12)
            self.assertLess(chk["erreur_ordre3"], 1e-12)
        fid2 = mod_z.chercher_fiduciaire_zauner(2, budget_s=0.3, graine=2026)
        self.assertLess(fid2["erreur_equiangularite"], 1e-12)
        fid3 = mod_z.chercher_fiduciaire_zauner(3, budget_s=0.4, graine=2026)
        self.assertLess(fid3["gap_welch"], 1e-7)
        self.assertLess(fid3["erreur_equiangularite"], 1e-4)
        fid4 = mod_z.chercher_fiduciaire_zauner(4, budget_s=0.4, graine=2026)
        self.assertLess(fid4["erreur_equiangularite"], 1e-8)

        # 2. SPARC sans données en --no-download doit lever une erreur explicite (pas ZeroDivisionError)
        with tempfile.TemporaryDirectory(prefix="os3d-sparc-empty-") as tmp:
            r = subprocess.run(
                [
                    sys.executable, str(ROOT / "pipelines" / "calcul_sparc_zero_dogme.py"),
                    "--no-download", "--data-dir", tmp, "--output", str(Path(tmp) / "out.json"),
                ],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("ZeroDivisionError", r.stderr)

    def test_07_assembleur_autonome_et_orchestrateur_offline(self):
        with tempfile.TemporaryDirectory(prefix="os3d-stage-") as tmp:
            stage = Path(tmp) / "dist"
            r_chk = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "construire_science_lab.py"), "--check-only"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_chk.returncode, 0, f"construire_science_lab --check-only échoué:\n{r_chk.stdout}\n{r_chk.stderr}")

            r_stg = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "construire_science_lab.py"), "--stage-dir", str(stage)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_stg.returncode, 0, f"construire_science_lab --stage-dir échoué:\n{r_stg.stdout}\n{r_stg.stderr}")
            for attendu in ("index.html", "app.js", "CNAME", ".nojekyll", "LICENSE", "SOURCES.md", "terre/index.html", "sparc/sparc_models.json"):
                self.assertTrue((stage / attendu).is_file(), f"Manquant dans dist/: {attendu}")
            self.assertFalse((stage / "tests").exists(), "tests/ ne doit pas être copié dans dist/")

            r_pipe = subprocess.run(
                [sys.executable, str(ROOT / "pipelines" / "run_all.py"), "--offline", "--output-dir", str(Path(tmp) / "pipe_out")],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(r_pipe.returncode, 0, f"run_all.py --offline échoué:\n{r_pipe.stdout}\n{r_pipe.stderr}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
