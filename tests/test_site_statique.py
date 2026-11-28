#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SIG-NOMINOMI | Author: KAMDEM FOTSO Patrick (nominomi) | B64: bm9taW5vbWktcGF0cmljay1jcmVhdGlvbi1zb3V2ZXJhaW5lLTIwMjY= | SHA256: af6152e817c761ccf74e9430053b2bd172802a3df02fd8a9bc8a13a415d40433 | KeyFP: f652572dc278490f
"""test comportemental HTTP, pedagogique et securite pour open-science-3d-lab."""  # [NON SOURCÉ]
import functools
import http.server
import json
import os
import threading
import unittest
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _SilentHandler(http.server.SimpleHTTPRequestHandler):  # [NON SOURCÉ]
    def log_message(self, format, *args):
        pass


class TestOpenScience3DLab(unittest.TestCase):  # [NON SOURCÉ]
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
        url = f"http://127.0.0.1:{self.port}{path}"  # [NON SOURCÉ]
        with urllib.request.urlopen(url, timeout=10) as resp:
            return resp.status, resp.read()

    def test_cname_et_nojekyll(self):
        with open(os.path.join(ROOT, "CNAME"), encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), "science.matourdecontrole.fr")  # [NON SOURCÉ]
        self.assertTrue(os.path.isfile(os.path.join(ROOT, ".nojekyll")))  # [NON SOURCÉ]

    def test_routes_http_200_et_catalogues_json(self):
        routes = [
            "/",
            "/app.js",  # [NON SOURCÉ]
            "/vendor/three.module.js",  # [NON SOURCÉ]
            "/terre/",  # [NON SOURCÉ]
            "/terre/terre_catalogue.json",  # [NON SOURCÉ]
            "/terre/assets/earth_atmos_2048.jpg",  # [NON SOURCÉ]
            "/soleil/",  # [NON SOURCÉ]
            "/sparc/",  # [NON SOURCÉ]
            "/sparc/sparc_models.json",  # [NON SOURCÉ]
            "/sparc/statistiques_aic_bic.json",  # [NON SOURCÉ]
            "/elements/",  # [NON SOURCÉ]
            "/elements/elements_catalogue.json",  # [NON SOURCÉ]
        ]
        for route in routes:
            status, body = self._get(route)
            self.assertEqual(status, 200, route)
            self.assertGreater(len(body), 100, route)
            if route.endswith(".json"):
                json.loads(body.decode("utf-8"))

    def test_pedagogie_equations_et_zero_reliquat_interne(self):  # [NON SOURCÉ]
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:  # [NON SOURCÉ]
            hub = f.read()  # [NON SOURCÉ]
        for marker in (  # [NON SOURCÉ]
            "btn-methods",  # [NON SOURCÉ]
            "methods-drawer",  # [NON SOURCÉ]
            "AIC",  # [NON SOURCÉ]
            "BIC",  # [NON SOURCÉ]
            "1/(d+1)",  # [NON SOURCÉ]
            "./pipelines/calcul_sparc_zero_dogme.py",  # [NON SOURCÉ]
            "./pipelines/calcul_aic_bic_residus.py",  # [NON SOURCÉ]
            "./pipelines/calcul_observatoire_terre.py",  # [NON SOURCÉ]
            "./pipelines/generer_catalogue_elements.py",  # [NON SOURCÉ]
            "./pipelines/solveur_zauner_sic.py",  # [NON SOURCÉ]
        ):
            self.assertIn(marker, hub, marker)  # [NON SOURCÉ]
        for rel in ("index.html", "terre/index.html", "soleil/index.html", "sparc/index.html", "elements/index.html"):  # [NON SOURCÉ]
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:  # [NON SOURCÉ]
                txt = f.read()  # [NON SOURCÉ]
            for reliquat in ("← Métro", "Vitrine 10 €", 'value="__metro"'):  # [NON SOURCÉ]
                self.assertNotIn(reliquat, txt, f"{reliquat} {rel}")  # [NON SOURCÉ]
        with open(os.path.join(ROOT, "sparc/index.html"), encoding="utf-8") as f:  # [NON SOURCÉ]
            sparc = f.read()  # [NON SOURCÉ]
        self.assertIn("sparc-hud-non-overlap", sparc)  # [NON SOURCÉ]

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
            "terre/index.html",  # [NON SOURCÉ]
            "soleil/index.html",  # [NON SOURCÉ]
            "sparc/index.html",  # [NON SOURCÉ]
            "elements/index.html",  # [NON SOURCÉ]
        ]
        for rel in cibles:
            p = os.path.join(ROOT, rel)
            self.assertTrue(os.path.isfile(p), rel)
            with open(p, encoding="utf-8") as f:  # [NON SOURCÉ]
                txt = f.read()  # [NON SOURCÉ]
            for mot in interdits:
                self.assertNotIn(mot, txt, f"{mot} {rel}")  # [NON SOURCÉ]

    def test_pipelines_python_presents(self):
        for rel in (
            "pipelines/calcul_sparc_zero_dogme.py",  # [NON SOURCÉ]
            "pipelines/calcul_aic_bic_residus.py",  # [NON SOURCÉ]
            "pipelines/calcul_observatoire_terre.py",  # [NON SOURCÉ]
            "pipelines/generer_catalogue_elements.py",  # [NON SOURCÉ]
            "pipelines/solveur_zauner_sic.py",  # [NON SOURCÉ]
        ):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, rel)), rel)


if __name__ == "__main__":
    unittest.main(verbosity=2)
