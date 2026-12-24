#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Épreuve du Labo 3D : les paires proposées restent éducatives et cataloguées.

Le laboratoire est volontairement limité à une liste blanche. Cette épreuve
refuse qu'on y ajoute plus tard une réaction classée « explosif », une paire
absente du catalogue, ou un élément radioactif.
"""
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "elements", "index.html")
CATALOGUE = os.path.join(ROOT, "elements", "elements_catalogue.json")


def paires_labo():
    with open(PAGE, encoding="utf-8") as f:
        texte = f.read()
    bloc = re.search(r"const LAB_PAIRS = \[(.*?)\];", texte, re.S)
    if not bloc:
        return []
    return re.findall(r'\[\s*"([A-Za-z]+)"\s*,\s*"([A-Za-z]+)"\s*\]', bloc.group(1))


class TestLaboSafe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paires = paires_labo()
        with open(CATALOGUE, encoding="utf-8") as f:
            cls.cat = json.load(f)
        cls.reactions = {(r["a"], r["b"]) for r in cls.cat["reactions"]} | {
            (r["b"], r["a"]) for r in cls.cat["reactions"]
        }
        cls.par_sym = {e["symbole"]: e for e in cls.cat["elements"]}

    def test_la_liste_est_presente_et_non_vide(self):
        self.assertGreaterEqual(len(self.paires), 8, "le Labo 3D doit proposer des expériences")
        self.assertEqual(len(self.paires), len(set(self.paires)), "pas de doublon")

    def test_chaque_paire_existe_dans_le_catalogue(self):
        for a, b in self.paires:
            self.assertIn((a, b), self.reactions, f"{a}+{b} absente du catalogue")

    def test_aucune_reaction_explosive(self):
        for r in self.cat["reactions"]:
            if (r["a"], r["b"]) in self.paires or (r["b"], r["a"]) in self.paires:
                self.assertNotEqual(r["type"], "explosif", f"{r['a']}+{r['b']} est classée explosive")

    def test_aucun_element_radioactif(self):
        for a, b in self.paires:
            for sym in (a, b):
                self.assertFalse(self.par_sym[sym].get("radioactif"), f"{sym} est radioactif")

    def test_bouton_et_reinitialisation_presents(self):
        with open(PAGE, encoding="utf-8") as f:
            texte = f.read()
        for marqueur in ("btnModeLabo", "btnVerser", "btnResetLab", "Simulation symbolique"):
            self.assertIn(marqueur, texte, marqueur)


if __name__ == "__main__":
    unittest.main(verbosity=2)
