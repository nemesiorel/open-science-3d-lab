#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Épreuve des liens actifs des observatoires.

Firebase sert les pages avec cleanUrls + trailingSlashBehavior=REMOVE :
`/terre` (sans barre finale). Dans ce mode, une référence relative
`./terre_catalogue.json` est résolue depuis `/` et donne `/terre_catalogue.json`,
donc 404. Toute ressource locale doit donc être écrite en absolu (`/terre/...`).

Cette épreuve a été écrite APRÈS avoir constaté le 404 en vrai, pour que le
même défaut ne repasse plus (les anciens tests ne vérifiaient que des fichiers
et des URL avec barre finale).
"""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = {
    "terre": os.path.join(ROOT, "terre", "index.html"),
    "sparc": os.path.join(ROOT, "sparc", "index.html"),
    "elements": os.path.join(ROOT, "elements", "index.html"),
    "soleil": os.path.join(ROOT, "soleil", "index.html"),
}

# fetch("...") · loader.load("...") · src="..." · href="..."
MOTIFS = (
    re.compile(r"""fetch\(\s*["']([^"']+)["']"""),
    re.compile(r"""\.load\(\s*["']([^"']+)["']"""),
    re.compile(r"""(?:src|href)\s*=\s*["']([^"']+)["']"""),
)


def references(texte):
    trouvees = set()
    for motif in MOTIFS:
        trouvees.update(motif.findall(texte))
    return trouvees


def est_locale(ref):
    if ref.startswith(("/", "#")):
        return False
    if re.match(r"^(https?:|data:|javascript:|mailto:|blob:)", ref, re.I):
        return False
    return True


class TestLiensActifs(unittest.TestCase):
    def test_aucune_reference_relative_dans_les_pages(self):
        fautes = []
        for page, chemin in PAGES.items():
            with open(chemin, encoding="utf-8") as f:
                texte = f.read()
            for ref in sorted(references(texte)):
                if est_locale(ref):
                    fautes.append(f"{page}: {ref}")
        self.assertEqual(fautes, [], "Ressources relatives (404 en cleanUrls) :\n" + "\n".join(fautes))

    def test_les_catalogues_sont_en_absolu(self):
        attendus = {
            "terre": "/terre/terre_catalogue.json",
            "sparc": "/sparc/sparc_models.json",
            "elements": "/elements/elements_catalogue.json",
        }
        for page, ref in attendus.items():
            with open(PAGES[page], encoding="utf-8") as f:
                texte = f.read()
            self.assertTrue(ref in texte, f"{page} doit charger {ref}")
            self.assertTrue('"./terre_catalogue.json"' not in texte, "terre: catalogue encore relatif")
            self.assertTrue('"./sparc_models.json"' not in texte, "sparc: catalogue encore relatif")
            self.assertTrue('"./elements_catalogue.json"' not in texte, "elements: catalogue encore relatif")


if __name__ == "__main__":
    unittest.main(verbosity=2)
