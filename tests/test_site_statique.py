#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests comportementaux HTTP, pédagogiques et sécurité pour open-science-3d-lab."""
import functools
import http.server
import json
import os
import threading
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _SilentHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class TestOpenScience3DLab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(_SilentHandler, directory=ROOT)
        cls.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _get(self, path):
        url = f"http://127.0.0.1:{self.port}{path}"
        with urllib.request.urlopen(url, timeout=10) as resp:
            return resp.status, resp.read()

    def test_cname_et_nojekyll(self):
        with open(os.path.join(ROOT, "CNAME"), encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), "science.matourdecontrole.fr")
        self.assertTrue(os.path.isfile(os.path.join(ROOT, ".nojekyll")))

    def test_routes_http_200_et_catalogues_json(self):
        routes = [
            "/",
            "/app.js",
            "/vendor/three.module.js",
            "/LICENSE",
            "/SOURCES.md",
            "/THIRD_PARTY_LICENSES.md",
            "/terre/",
            "/terre/terre_catalogue.json",
            "/terre/assets/earth_atmos_2048.jpg",
            "/soleil/",
            "/sparc/",
            "/sparc/sparc_models.json",
            "/sparc/statistiques_aic_bic.json",
            "/sparc/hypotheses_h1_h7.json",
            "/elements/",
            "/elements/elements_catalogue.json",
        ]
        for route in routes:
            status, body = self._get(route)
            self.assertEqual(status, 200, route)
            self.assertGreater(len(body), 100, route)
            if route.endswith(".json"):
                json.loads(body.decode("utf-8"))

    def test_pedagogie_equations_et_zero_reliquat_interne(self):
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
            hub = f.read()
        for marker in (
            "btn-methods",
            "methods-drawer",
            "AIC",
            "BIC",
            "1/(d+1)",
            "./pipelines/calcul_sparc_zero_dogme.py",
            "./pipelines/calcul_aic_bic_residus.py",
            "./pipelines/calcul_observatoire_terre.py",
            "./pipelines/generer_catalogue_elements.py",
            "./pipelines/solveur_zauner_sic.py",
            "./SOURCES.md",
            "./LICENSE",
        ):
            self.assertIn(marker, hub, marker)
        for rel in ("index.html", "terre/index.html", "soleil/index.html", "sparc/index.html", "elements/index.html"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                txt = f.read()
            for reliquat in ("← Métro", "Vitrine 10 €", 'value="__metro"'):
                self.assertNotIn(reliquat, txt, f"{reliquat} {rel}")
        with open(os.path.join(ROOT, "sparc/index.html"), encoding="utf-8") as f:
            sparc = f.read()
        self.assertIn("sparc-hud-non-overlap", sparc)

    def test_aucune_fuite_locale_ou_privee(self):
        interdits = [
            "/modules/observatoire-",
            "/modules/constellation/",
            "/modules/metro/",
            "/modules/labo-spatial-vitrine/",
            "127.0.0.1:8799",
            "127.0.0.1:8795",
            "127.0.0.1:8790",
            "/home/orel",
            "ghp_",
        ]
        cibles = [
            "index.html",
            "app.js",
            "terre/index.html",
            "soleil/index.html",
            "sparc/index.html",
            "elements/index.html",
        ]
        for rel in cibles:
            p = os.path.join(ROOT, rel)
            self.assertTrue(os.path.isfile(p), rel)
            with open(p, encoding="utf-8") as f:
                txt = f.read()
            for mot in interdits:
                self.assertNotIn(mot, txt, f"{mot} {rel}")

    def test_pipelines_python_presents(self):
        for rel in (
            "pipelines/calcul_sparc_zero_dogme.py",
            "pipelines/calcul_aic_bic_residus.py",
            "pipelines/calcul_hypotheses_h1_h7.py",
            "pipelines/calcul_observatoire_terre.py",
            "pipelines/generer_catalogue_elements.py",
            "pipelines/solveur_zauner_sic.py",
            "pipelines/run_all.py",
        ):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), rel)


if __name__ == "__main__":
    unittest.main(verbosity=2)
