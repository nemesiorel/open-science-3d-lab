#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Générateur déterministe du catalogue scientifique des 118 éléments
pour l'Observatoire Éléments 3D — Matière, Vivant & Nature.

Sources de référence :
- IUPAC Periodic Table of Elements (2024)
- John Emsley, Nature's Building Blocks / The Elements of Murder
- Remick & Helmann (2023), The Periodic Table of Life, Advances in Microbial Physiology
- WHO / ATSDR Toxicological Profiles, NIST Chemistry WebBook, IAEA LiveChart
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = str(REPO_ROOT / "elements" / "elements_catalogue.json")

# (z, symbole, nom, famille, periode, groupe, masse, etat_20c, en_pauling, radioactif, statut_vivant, abondance_croute_ppm, demi_vie)
ELEMENTS_BASE = [
    (1, "H", "Hydrogène", "non_metal", 1, 1, 1.008, "gaz", 2.20, False, "essentiel", 1400, None),
    (2, "He", "Hélium", "gaz_noble", 1, 18, 4.0026, "gaz", None, False, "non_essentiel", 0.008, None),
    (3, "Li", "Lithium", "alcalin", 2, 1, 6.94, "solide", 0.98, False, "benefique", 20, None),
    (4, "Be", "Béryllium", "alcalino_terreux", 2, 2, 9.0122, "solide", 1.57, False, "toxique", 2.8, None),
    (5, "B", "Bore", "metalloide", 2, 13, 10.81, "solide", 2.04, False, "oligo", 10, None),
    (6, "C", "Carbone", "non_metal", 2, 14, 12.011, "solide", 2.55, False, "essentiel", 200, None),
    (7, "N", "Azote", "non_metal", 2, 15, 14.007, "gaz", 3.04, False, "essentiel", 19, None),
    (8, "O", "Oxygène", "non_metal", 2, 16, 15.999, "gaz", 3.44, False, "essentiel", 461000, None),
    (9, "F", "Fluor", "halogene", 2, 17, 18.998, "gaz", 3.98, False, "benefique", 585, None),
    (10, "Ne", "Néon", "gaz_noble", 2, 18, 20.180, "gaz", None, False, "non_essentiel", 0.005, None),
    (11, "Na", "Sodium", "alcalin", 3, 1, 22.990, "solide", 0.93, False, "essentiel", 23600, None),
    (12, "Mg", "Magnésium", "alcalino_terreux", 3, 2, 24.305, "solide", 1.31, False, "essentiel", 23300, None),
    (13, "Al", "Aluminium", "metal_pauvre", 3, 13, 26.982, "solide", 1.61, False, "non_essentiel", 82300, None),
    (14, "Si", "Silicium", "metalloide", 3, 14, 28.085, "solide", 1.90, False, "benefique", 282000, None),
    (15, "P", "Phosphore", "non_metal", 3, 15, 30.974, "solide", 2.19, False, "essentiel", 1050, None),
    (16, "S", "Soufre", "non_metal", 3, 16, 32.06, "solide", 2.58, False, "essentiel", 350, None),
    (17, "Cl", "Chlore", "halogene", 3, 17, 35.45, "gaz", 3.16, False, "essentiel", 145, None),
    (18, "Ar", "Argon", "gaz_noble", 3, 18, 39.948, "gaz", None, False, "non_essentiel", 3.5, None),
    (19, "K", "Potassium", "alcalin", 4, 1, 39.098, "solide", 0.82, False, "essentiel", 20900, None),
    (20, "Ca", "Calcium", "alcalino_terreux", 4, 2, 40.078, "solide", 1.00, False, "essentiel", 41500, None),
    (21, "Sc", "Scandium", "metal_transition", 4, 3, 44.956, "solide", 1.36, False, "non_essentiel", 22, None),
    (22, "Ti", "Titane", "metal_transition", 4, 4, 47.867, "solide", 1.54, False, "non_essentiel", 5650, None),
    (23, "V", "Vanadium", "metal_transition", 4, 5, 50.942, "solide", 1.63, False, "benefique", 120, None),
    (24, "Cr", "Chrome", "metal_transition", 4, 6, 51.996, "solide", 1.66, False, "toxique", 102, None),
    (25, "Mn", "Manganèse", "metal_transition", 4, 7, 54.938, "solide", 1.55, False, "oligo", 950, None),
    (26, "Fe", "Fer", "metal_transition", 4, 8, 55.845, "solide", 1.83, False, "essentiel", 56300, None),
    (27, "Co", "Cobalt", "metal_transition", 4, 9, 58.933, "solide", 1.88, False, "oligo", 25, None),
    (28, "Ni", "Nickel", "metal_transition", 4, 10, 58.693, "solide", 1.91, False, "benefique", 84, None),
    (29, "Cu", "Cuivre", "metal_transition", 4, 11, 63.546, "solide", 1.90, False, "oligo", 60, None),
    (30, "Zn", "Zinc", "metal_transition", 4, 12, 65.38, "solide", 1.65, False, "oligo", 70, None),
    (31, "Ga", "Gallium", "metal_pauvre", 4, 13, 69.723, "solide", 1.81, False, "non_essentiel", 19, None),
    (32, "Ge", "Germanium", "metalloide", 4, 14, 72.630, "solide", 2.01, False, "non_essentiel", 1.5, None),
    (33, "As", "Arsenic", "metalloide", 4, 15, 74.922, "solide", 2.18, False, "toxique", 1.8, None),
    (34, "Se", "Sélénium", "non_metal", 4, 16, 78.971, "solide", 2.55, False, "oligo", 0.05, None),
    (35, "Br", "Brome", "halogene", 4, 17, 79.904, "liquide", 2.96, False, "oligo", 2.4, None),
    (36, "Kr", "Krypton", "gaz_noble", 4, 18, 83.798, "gaz", 3.00, False, "non_essentiel", 0.0001, None),
    (37, "Rb", "Rubidium", "alcalin", 5, 1, 85.468, "solide", 0.82, False, "non_essentiel", 90, None),
    (38, "Sr", "Strontium", "alcalino_terreux", 5, 2, 87.62, "solide", 0.95, False, "non_essentiel", 370, None),
    (39, "Y", "Yttrium", "metal_transition", 5, 3, 88.906, "solide", 1.22, False, "non_essentiel", 33, None),
    (40, "Zr", "Zirconium", "metal_transition", 5, 4, 91.224, "solide", 1.33, False, "non_essentiel", 165, None),
    (41, "Nb", "Niobium", "metal_transition", 5, 5, 92.906, "solide", 1.60, False, "non_essentiel", 20, None),
    (42, "Mo", "Molybdène", "metal_transition", 5, 6, 95.95, "solide", 2.16, False, "oligo", 1.2, None),
    (43, "Tc", "Technétium", "metal_transition", 5, 7, 98.0, "solide", 1.90, True, "radioactif", 0.0, "4,2 Ma (Tc-98) / 6 h (Tc-99m)"),
    (44, "Ru", "Ruthénium", "metal_transition", 5, 8, 101.07, "solide", 2.20, False, "non_essentiel", 0.001, None),
    (45, "Rh", "Rhodium", "metal_transition", 5, 9, 102.91, "solide", 2.28, False, "non_essentiel", 0.001, None),
    (46, "Pd", "Palladium", "metal_transition", 5, 10, 106.42, "solide", 2.20, False, "non_essentiel", 0.015, None),
    (47, "Ag", "Argent", "metal_transition", 5, 11, 107.87, "solide", 1.93, False, "non_essentiel", 0.075, None),
    (48, "Cd", "Cadmium", "metal_transition", 5, 12, 112.41, "solide", 1.69, False, "toxique", 0.15, None),
    (49, "In", "Indium", "metal_pauvre", 5, 13, 114.82, "solide", 1.78, False, "non_essentiel", 0.25, None),
    (50, "Sn", "Étain", "metal_pauvre", 5, 14, 118.71, "solide", 1.96, False, "non_essentiel", 2.3, None),
    (51, "Sb", "Antimoine", "metalloide", 5, 15, 121.76, "solide", 2.05, False, "toxique", 0.2, None),
    (52, "Te", "Tellure", "metalloide", 5, 16, 127.60, "solide", 2.10, False, "toxique", 0.001, None),
    (53, "I", "Iode", "halogene", 5, 17, 126.90, "solide", 2.66, False, "oligo", 0.45, None),
    (54, "Xe", "Xénon", "gaz_noble", 5, 18, 131.29, "gaz", 2.60, False, "non_essentiel", 0.00003, None),
    (55, "Cs", "Césium", "alcalin", 6, 1, 132.91, "solide", 0.79, False, "non_essentiel", 3.0, None),
    (56, "Ba", "Baryum", "alcalino_terreux", 6, 2, 137.33, "solide", 0.89, False, "toxique", 425, None),
    (57, "La", "Lanthane", "lanthanide", 6, 3, 138.91, "solide", 1.10, False, "benefique", 39, None),
    (58, "Ce", "Cérium", "lanthanide", 6, 3, 140.12, "solide", 1.12, False, "benefique", 66.5, None),
    (59, "Pr", "Praséodyme", "lanthanide", 6, 3, 140.91, "solide", 1.13, False, "non_essentiel", 9.2, None),
    (60, "Nd", "Néodyme", "lanthanide", 6, 3, 144.24, "solide", 1.14, False, "non_essentiel", 41.5, None),
    (61, "Pm", "Prométhium", "lanthanide", 6, 3, 145.0, "solide", 1.13, True, "radioactif", 0.0, "17,7 ans (Pm-145)"),
    (62, "Sm", "Samarium", "lanthanide", 6, 3, 150.36, "solide", 1.17, False, "non_essentiel", 7.05, None),
    (63, "Eu", "Europium", "lanthanide", 6, 3, 151.96, "solide", 1.20, False, "non_essentiel", 2.0, None),
    (64, "Gd", "Gadolinium", "lanthanide", 6, 3, 157.25, "solide", 1.20, False, "non_essentiel", 6.2, None),
    (65, "Tb", "Terbium", "lanthanide", 6, 3, 158.93, "solide", 1.20, False, "non_essentiel", 1.2, None),
    (66, "Dy", "Dysprosium", "lanthanide", 6, 3, 162.50, "solide", 1.22, False, "non_essentiel", 5.2, None),
    (67, "Ho", "Holmium", "lanthanide", 6, 3, 164.93, "solide", 1.23, False, "non_essentiel", 1.3, None),
    (68, "Er", "Erbium", "lanthanide", 6, 3, 167.26, "solide", 1.24, False, "non_essentiel", 3.5, None),
    (69, "Tm", "Thulium", "lanthanide", 6, 3, 168.93, "solide", 1.25, False, "non_essentiel", 0.52, None),
    (70, "Yb", "Ytterbium", "lanthanide", 6, 3, 173.05, "solide", 1.10, False, "non_essentiel", 3.2, None),
    (71, "Lu", "Lutécium", "lanthanide", 6, 3, 174.97, "solide", 1.27, False, "non_essentiel", 0.8, None),
    (72, "Hf", "Hafnium", "metal_transition", 6, 4, 178.49, "solide", 1.30, False, "non_essentiel", 3.0, None),
    (73, "Ta", "Tantale", "metal_transition", 6, 5, 180.95, "solide", 1.50, False, "non_essentiel", 2.0, None),
    (74, "W", "Tungstène", "metal_transition", 6, 6, 183.84, "solide", 2.36, False, "benefique", 1.25, None),
    (75, "Re", "Rhénium", "metal_transition", 6, 7, 186.21, "solide", 1.90, False, "non_essentiel", 0.0007, None),
    (76, "Os", "Osmium", "metal_transition", 6, 8, 190.23, "solide", 2.20, False, "toxique", 0.0015, None),
    (77, "Ir", "Iridium", "metal_transition", 6, 9, 192.22, "solide", 2.20, False, "non_essentiel", 0.001, None),
    (78, "Pt", "Platine", "metal_transition", 6, 10, 195.08, "solide", 2.28, False, "non_essentiel", 0.005, None),
    (79, "Au", "Or", "metal_transition", 6, 11, 196.97, "solide", 2.54, False, "non_essentiel", 0.004, None),
    (80, "Hg", "Mercure", "metal_transition", 6, 12, 200.59, "liquide", 2.00, False, "toxique", 0.085, None),
    (81, "Tl", "Thallium", "metal_pauvre", 6, 13, 204.38, "solide", 1.62, False, "toxique", 0.85, None),
    (82, "Pb", "Plomb", "metal_pauvre", 6, 14, 207.2, "solide", 2.33, False, "toxique", 14, None),
    (83, "Bi", "Bismuth", "metal_pauvre", 6, 15, 208.98, "solide", 2.02, True, "non_essentiel", 0.0085, "1,9×10¹⁹ ans (quasi stable)"),
    (84, "Po", "Polonium", "metalloide", 6, 16, 209.0, "solide", 2.00, True, "radioactif", 0.0, "138 jours (Po-210)"),
    (85, "At", "Astate", "halogene", 6, 17, 210.0, "solide", 2.20, True, "radioactif", 0.0, "8,1 h (At-210)"),
    (86, "Rn", "Radon", "gaz_noble", 6, 18, 222.0, "gaz", 2.20, True, "radioactif", 0.0, "3,82 jours (Rn-222)"),
    (87, "Fr", "Francium", "alcalin", 7, 1, 223.0, "solide", 0.70, True, "radioactif", 0.0, "22 minutes (Fr-223)"),
    (88, "Ra", "Radium", "alcalino_terreux", 7, 2, 226.0, "solide", 0.90, True, "radioactif", 0.0, "1 600 ans (Ra-226)"),
    (89, "Ac", "Actinium", "actinide", 7, 3, 227.0, "solide", 1.10, True, "radioactif", 0.0, "21,8 ans (Ac-227)"),
    (90, "Th", "Thorium", "actinide", 7, 3, 232.04, "solide", 1.30, True, "radioactif", 9.6, "14,05 Ga (Th-232)"),
    (91, "Pa", "Protactinium", "actinide", 7, 3, 231.04, "solide", 1.50, True, "radioactif", 0.0, "32 760 ans (Pa-231)"),
    (92, "U", "Uranium", "actinide", 7, 3, 238.03, "solide", 1.38, True, "radioactif", 2.7, "4,47 Ga (U-238)"),
    (93, "Np", "Neptunium", "actinide", 7, 3, 237.0, "solide", 1.36, True, "radioactif", 0.0, "2,14 Ma (Np-237)"),
    (94, "Pu", "Plutonium", "actinide", 7, 3, 244.0, "solide", 1.28, True, "radioactif", 0.0, "24 110 ans (Pu-239)"),
    (95, "Am", "Américium", "actinide", 7, 3, 243.0, "solide", 1.30, True, "radioactif", 0.0, "432 ans (Am-241)"),
    (96, "Cm", "Curium", "actinide", 7, 3, 247.0, "solide", 1.30, True, "radioactif", 0.0, "15,6 Ma (Cm-247)"),
    (97, "Bk", "Berkélium", "actinide", 7, 3, 247.0, "solide", 1.30, True, "radioactif", 0.0, "1 380 ans (Bk-247)"),
    (98, "Cf", "Californium", "actinide", 7, 3, 251.0, "solide", 1.30, True, "radioactif", 0.0, "898 ans (Cf-251)"),
    (99, "Es", "Einsteinium", "actinide", 7, 3, 252.0, "solide", 1.30, True, "radioactif", 0.0, "471,7 jours (Es-252)"),
    (100, "Fm", "Fermium", "actinide", 7, 3, 257.0, "inconnu", 1.30, True, "jamais_teste", 0.0, "100,5 jours (Fm-257, traces)"),
    (101, "Md", "Mendélévium", "actinide", 7, 3, 258.0, "inconnu", 1.30, True, "jamais_teste", 0.0, "51,5 jours (atomes isolés)"),
    (102, "No", "Nobélium", "actinide", 7, 3, 259.0, "inconnu", 1.30, True, "jamais_teste", 0.0, "58 minutes (No-259)"),
    (103, "Lr", "Lawrencium", "actinide", 7, 3, 266.0, "inconnu", 1.30, True, "jamais_teste", 0.0, "11 heures (Lr-266)"),
    (104, "Rf", "Rutherfordium", "metal_transition", 7, 4, 267.0, "inconnu", None, True, "jamais_teste", 0.0, "1,3 heure (Rf-267)"),
    (105, "Db", "Dubnium", "metal_transition", 7, 5, 268.0, "inconnu", None, True, "jamais_teste", 0.0, "28 heures (Db-268)"),
    (106, "Sg", "Seaborgium", "metal_transition", 7, 6, 269.0, "inconnu", None, True, "jamais_teste", 0.0, "14 minutes (Sg-269)"),
    (107, "Bh", "Bohrium", "metal_transition", 7, 7, 270.0, "inconnu", None, True, "jamais_teste", 0.0, "61 secondes (Bh-270)"),
    (108, "Hs", "Hassium", "metal_transition", 7, 8, 277.0, "inconnu", None, True, "jamais_teste", 0.0, "12 minutes (Hs-277)"),
    (109, "Mt", "Meitnérium", "metal_transition", 7, 9, 278.0, "inconnu", None, True, "jamais_teste", 0.0, "4,5 secondes (Mt-278)"),
    (110, "Ds", "Darmstadtium", "metal_transition", 7, 10, 281.0, "inconnu", None, True, "jamais_teste", 0.0, "12,7 secondes (Ds-281)"),
    (111, "Rg", "Roentgenium", "metal_transition", 7, 11, 282.0, "inconnu", None, True, "jamais_teste", 0.0, "100 secondes (Rg-282)"),
    (112, "Cn", "Copernicium", "metal_transition", 7, 12, 285.0, "inconnu", None, True, "jamais_teste", 0.0, "28 secondes (Cn-285)"),
    (113, "Nh", "Nihonium", "metal_pauvre", 7, 13, 286.0, "inconnu", None, True, "jamais_teste", 0.0, "9,5 secondes (Nh-286)"),
    (114, "Fl", "Flérovium", "metal_pauvre", 7, 14, 289.0, "inconnu", None, True, "jamais_teste", 0.0, "1,9 seconde (Fl-289)"),
    (115, "Mc", "Moscovium", "metal_pauvre", 7, 15, 290.0, "inconnu", None, True, "jamais_teste", 0.0, "0,65 seconde (Mc-290)"),
    (116, "Lv", "Livermorium", "metal_pauvre", 7, 16, 293.0, "inconnu", None, True, "jamais_teste", 0.0, "53 millisecondes (Lv-293)"),
    (117, "Ts", "Tennesse", "halogene", 7, 17, 294.0, "inconnu", None, True, "jamais_teste", 0.0, "51 millisecondes (Ts-294)"),
    (118, "Og", "Oganesson", "gaz_noble", 7, 18, 294.0, "inconnu", None, True, "jamais_teste", 0.0, "0,7 milliseconde (Og-294)"),
]

# Fiches détaillées chirurgicales pour les éléments majeurs et emblématiques
DETAILS = {
    "H": {
        "formes": [
            {"forme": "H₂O (Eau liquide)", "etat": "Liquide", "impact_vivant": "Solvant universel de la vie (~60 % du corps humain).", "niveau": "vital"},
            {"forme": "H⁺ / H₃O⁺ (Protons, pH)", "etat": "Ion aqueux", "impact_vivant": "Moteur des pompes à protons (ATP synthase) ; pH sanguin verrouillé à 7,35–7,45.", "niveau": "vital"},
            {"forme": "H₂ (Dihydrogène gaz)", "etat": "Gaz", "impact_vivant": "Non toxique chimiquement mais asphyxiant et explosif à l'air ; carburant des archées méthanogènes.", "niveau": "neutre"},
            {"forme": "D₂O (Eau lourde, Deutérium)", "etat": "Liquide", "impact_vivant": "Toxique au-delà de ~25 % de remplacement (ralentit la mitose par effet isotopique).", "niveau": "toxique"},
            {"forme": "³H (Tritium, radio-isotope)", "etat": "Gaz / Eau tritiée", "impact_vivant": "Émetteur bêta faible (12,3 ans) ; radiotoxique s'il s'incorpore à l'ADN.", "niveau": "radiotoxique"},
        ],
        "vivant": {
            "humain": "10 % de la masse corporelle (~63 % des atomes). Présent dans l'eau, les lipides, protéines, sucres et liaisons hydrogène de l'ADN.",
            "microbes": "Source d'énergie primordiale aux sources hydrothermales (Lost City) pour les bactéries et archées hydrogénotrophes.",
            "plantes_animaux": "Arraché à l'eau lors de la photosynthèse pour réduire le CO₂ en glucides."
        },
        "nature": {
            "eau_air": "Forme les océans (H₂O) ; H₂ libre s'échappe rapidement vers l'espace par faible gravité terrestre.",
            "geologie": "Incorporé dans les minéraux hydratés (argiles, micas, serpentinite du manteau).",
            "cycle": "Cycle hydrologique planétaire et serpentinisation des fonds océaniques."
        }
    },
    "He": {
        "formes": [
            {"forme": "He (Gaz monoatomique)", "etat": "Gaz", "impact_vivant": "Chimiquement inerte ; modifie la résonance vocale ; utilisé en mélange Héliox (plongée profonde, asthme sévère). Asphyxiant si pur.", "niveau": "medical"},
            {"forme": "He liquide (−269 °C)", "etat": "Cryogénique", "impact_vivant": "Refroidit les aimants supraconducteurs des IRM ; brûlures cryogéniques instantanées au contact.", "niveau": "neutre"},
        ],
        "vivant": {
            "humain": "Aucune réaction biochimique connue. Remplace l'azote en plongée profonde (Héliox/Trimix) pour éviter la narcose.",
            "microbes": "Aucun métabolisme capable de fixer ou transformer l'hélium.",
            "plantes_animaux": "Inerte ; ne traverse les tissus que par diffusion physique passive."
        },
        "nature": {
            "eau_air": "Très peu soluble dans l'eau ; s'échappe en continu de l'atmosphère terrestre vers l'espace.",
            "geologie": "Produit en profondeur par désintégration alpha de l'uranium et du thorium, piégé dans les poches de gaz naturel.",
            "cycle": "Flux à sens unique : croûte radioactive → atmosphère → échappement spatial."
        }
    },
    "Li": {
        "formes": [
            {"forme": "Li⁺ (Carbonate de lithium, médicament)", "etat": "Sel / Ion", "impact_vivant": "Thymorégulateur majeur (trouble bipolaire) ; marge thérapeutique étroite (néphrotoxique en surdose).", "niveau": "medical"},
            {"forme": "Li⁰ (Métal pur)", "etat": "Solide", "impact_vivant": "Réagit violemment avec l'eau et la sueur en formant LiOH corrosif + H₂ inflammable.", "niveau": "toxique"},
            {"forme": "LiPF₆ (Électrolyte batteries)", "etat": "Sel organique", "impact_vivant": "Libère du HF (acide fluorhydrique mortel) au contact de l'humidité ou en incendie.", "niveau": "mortel"},
        ],
        "vivant": {
            "humain": "Traces naturelles (~2 mg). En psychiatrie, module la glycogène synthase kinase-3 (GSK-3) et les canaux ioniques.",
            "microbes": "Toléré à faible dose ; certaines bactéries halophiles des salars survivent dans des saumures riches en Li⁺.",
            "plantes_animaux": "Absorbé par les plantes (solanacées) en compétition avec Na⁺ et K⁺ ; toxique à forte concentration."
        },
        "nature": {
            "eau_air": "Le métal s'oxyde vite à l'air et réagit vivement avec l'eau (2 Li + 2 H₂O → 2 LiOH + H₂).",
            "geologie": "Concentré dans les pegmatites (spodumène) et les saumures évaporitiques des Andes (Salar d'Uyuni, Atacama).",
            "cycle": "Altération des roches continentales → rivières → bassins endoréiques et océans."
        }
    },
    "Be": {
        "formes": [
            {"forme": "Be⁰ / BeO (Poussières métalliques & oxyde)", "etat": "Solide / Aérosol", "impact_vivant": "Extrêmement toxique par inhalation : provoque la bérylliose chronique (fibrose pulmonaire immunitaire) et cancer du poumon.", "niveau": "mortel"},
            {"forme": "Be²⁺ (Sels solubles)", "etat": "Ion", "impact_vivant": "Déplace Mg²⁺ dans les enzymes clés (ATPases, kinases) et bloque la réparation de l'ADN.", "niveau": "toxique"},
            {"forme": "Béryl / Émeraude (Be₃Al₂Si₆O₁₈)", "etat": "Minéral", "impact_vivant": "Silicate très stable et inerte tant qu'il n'est pas broyé en poussière respirable.", "niveau": "neutre"},
        ],
        "vivant": {
            "humain": "Un des éléments non radioactifs les plus toxiques. Sensibilisation allergique mortelle même à des traces de poussières.",
            "microbes": "Inhibiteur puissant des phosphatases et kinases bactériennes.",
            "plantes_animaux": "Toxique pour les racines ; inhibe la germination en remplaçant le magnésium."
        },
        "nature": {
            "eau_air": "Protégé par une fine couche d'oxyde BeO imperméable à l'air et à l'eau froide.",
            "geologie": "Rare ; forme le béryl (émeraude, aigue-marine) dans les pegmatites granitiques.",
            "cycle": "Peu mobile dans les sols neutres ; mobilisé uniquement en milieu très acide."
        }
    },
    "C": {
        "formes": [
            {"forme": "Biomolécules (ADN, protéines, lipides, sucres)", "etat": "Organique", "impact_vivant": "Charpente universelle de toute vie connue sur Terre (tétravalence unique).", "niveau": "vital"},
            {"forme": "CO₂ (Dioxyde de carbone)", "etat": "Gaz / Bicarbonate", "impact_vivant": "Déchet respiratoire vital pour le pH sanguin (tampon HCO₃⁻) ; asphyxiant/acidose au-delà de 5 % dans l'air.", "niveau": "vital"},
            {"forme": "CO (Monoxyde de carbone)", "etat": "Gaz", "impact_vivant": "Se lie à l'hémoglobine ~230× plus fort que l'O₂ : asphyxie cellulaire rapide et mortelle.", "niveau": "mortel"},
            {"forme": "CN⁻ / HCN (Cyanure)", "etat": "Ion / Gaz", "impact_vivant": "Bloque la cytochrome c oxydase mitochondriale : arrêt de la respiration cellulaire en quelques minutes.", "niveau": "mortel"},
            {"forme": "Graphite / Diamant / Charbon actif", "etat": "Solide", "impact_vivant": "Inertes ; le charbon actif est un antidote médical absorbant les poisons digestifs.", "niveau": "medical"},
            {"forme": "Nanotubes de carbone / Suies PM2.5", "etat": "Nanoparticule", "impact_vivant": "Inflammation pulmonaire chronique (effet fibre type amiante pour certains nanotubes longs).", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "18,5 % de la masse corporelle. Base de toutes les molécules organiques et de l'équilibre acido-basique.",
            "microbes": "Métabolisé sous toutes formes : méthanogenèse (CH₄), fermentation, chimiosynthèse, dégradation d'hydrocarbures.",
            "plantes_animaux": "Fixé par la photosynthèse (RuBisCO) à partir du CO₂ atmosphérique pour bâtir toute la biosphère."
        },
        "nature": {
            "eau_air": "CO₂ dissous forme l'acide carbonique (acidification océanique) et règle l'effet de serre.",
            "geologie": "Stocké massivement dans les calcaires (CaCO₃), dolomies, charbon, pétrole et manteau (diamants).",
            "cycle": "Grand cycle du carbone (atmosphère ↔ océans ↔ biosphère ↔ lithosphère)."
        }
    },
    "N": {
        "formes": [
            {"forme": "Acides aminés & Bases ADN (NH₂, hétérocycles)", "etat": "Organique", "impact_vivant": "Indispensable à toutes les protéines et à l'information génétique.", "niveau": "vital"},
            {"forme": "N₂ (Diazote, 78 % de l'air)", "etat": "Gaz", "impact_vivant": "Inerte à 1 atm ; narcotique sous pression (ivresse des profondeurs en plongée) ; asphyxiant si pur.", "niveau": "neutre"},
            {"forme": "NO (Monoxyde d'azote)", "etat": "Gaz radicalaire", "impact_vivant": "Messager vasodilatateur vital dans les vaisseaux sanguins (Prix Nobel 1998) ; toxique à forte dose.", "niveau": "vital"},
            {"forme": "N₂O (Protoxyde d'azote)", "etat": "Gaz", "impact_vivant": "Anesthésiant médical ; neurotoxique en abus chronique (inactive la vitamine B12).", "niveau": "medical"},
            {"forme": "NH₃ / NH₄⁺ (Ammoniac)", "etat": "Gaz / Ion", "impact_vivant": "Déchet métabolique neurotoxique converti en urée par le foie ; corrosif par inhalation.", "niveau": "toxique"},
            {"forme": "NO₂⁻ / NO₃⁻ (Nitrites, Nitrates)", "etat": "Ions", "impact_vivant": "Engrais majeurs ; en excès, méthémoglobinémie et nitrosamines cancérigènes.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "3,2 % de la masse corporelle (protéines, ADN, neurotransmetteurs, NO vasculaire).",
            "microbes": "Seules certaines bactéries (Rhizobium, cyanobactéries) possèdent la nitrogénase cassant la triple liaison N≡N.",
            "plantes_animaux": "Facteur limitant majeur de la croissance végétale ; absorbé en NO₃⁻ et NH₄⁺."
        },
        "nature": {
            "eau_air": "78 % de l'atmosphère ; la foudre oxyde N₂ en NOₓ qui retombent en nitrates.",
            "geologie": "Peu abondant dans les roches silicatées, concentré dans les dépôts de salpêtre et sédiments organiques.",
            "cycle": "Cycle de l'azote : fixation → nitrification → assimilation → dénitrification."
        }
    },
    "O": {
        "formes": [
            {"forme": "O₂ (Dioxygène, 21 % de l'air)", "etat": "Gaz", "impact_vivant": "Accepteur final d'électrons de la respiration aérobie ; toxique (hyperoxie, radicaux libres) au-dessus de 1,6 bar.", "niveau": "vital"},
            {"forme": "O₃ (Ozone)", "etat": "Gaz", "impact_vivant": "Bouclier anti-UV vital en stratosphère ; oxydant pulmonaire toxique au niveau du sol.", "niveau": "toxique"},
            {"forme": "ROS (H₂O₂, O₂•⁻, •OH — Espèces réactives)", "etat": "Radicaux", "impact_vivant": "Armes immunitaires des globules blancs, mais causent stress oxydatif et vieillissement cellulaire.", "niveau": "toxique"},
            {"forme": "H₂O & Oxydes biologiques", "etat": "Liquide / Organique", "impact_vivant": "65 % de la masse du corps humain.", "niveau": "vital"},
        ],
        "vivant": {
            "humain": "Élément le plus abondant en masse (65 %). Sans O₂, le cerveau subit des lésions irréversibles en ~4–6 minutes.",
            "microbes": "Les anaérobies stricts sont tués par O₂ ; les cyanobactéries ont provoqué la Grande Oxydation il y a 2,4 Ga.",
            "plantes_animaux": "Produit par les plantes/algues (photolyse de l'eau), consommé par la respiration de tous les animaux."
        },
        "nature": {
            "eau_air": "21 % de l'atmosphère et 89 % de la masse des océans.",
            "geologie": "Élément n°1 de la croûte terrestre (46 % en masse) sous forme de silicates, quartz (SiO₂) et oxydes.",
            "cycle": "Couplé à la photosynthèse, la respiration et l'oxydation des roches ferreuses."
        }
    },
    "F": {
        "formes": [
            {"forme": "F₂ (Difluor gazeux)", "etat": "Gaz", "impact_vivant": "Élément le plus réactif du tableau : enflamme l'eau, le verre et les chairs au contact.", "niveau": "mortel"},
            {"forme": "HF (Acide fluorhydrique)", "etat": "Liquide / Gaz", "impact_vivant": "Pénètre la peau sans douleur immédiate, chélate le Ca²⁺ sanguin et provoque un arrêt cardiaque.", "niveau": "mortel"},
            {"forme": "F⁻ (Fluorure à faible dose)", "etat": "Ion", "impact_vivant": "Renforce l'émail dentaire (fluoroapatite) ; fluorose osseuse/dentaire en excès.", "niveau": "medical"},
            {"forme": "PFAS (Perfluorés)", "etat": "Organofluorés", "impact_vivant": "Liaison C–F quasi indestructible (« polluants éternels »), perturbateurs endocriniens et immunitaires.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Non strictement essentiel mais protecteur dentaire à dose trace ; toxique dès quelques mg/kg.",
            "microbes": "Inhibe l'énolase bactérienne ; quelques bactéries synthétisent du fluoroacétate.",
            "plantes_animaux": "Certaines plantes africaines (Dichapetalum) fabriquent du fluoroacétate mortel contre les herbivores."
        },
        "nature": {
            "eau_air": "F₂ réagit explosivement avec l'eau ; dans la nature n'existe jamais libre, uniquement en fluorures.",
            "geologie": "Fluorine (CaF₂), cryolite et apatites.",
            "cycle": "Dégazage volcanique (HF) et altération de la fluorine."
        }
    },
    "Na": {
        "formes": [
            {"forme": "Na⁺ (Ion sodium / NaCl sel)", "etat": "Ion aqueux", "impact_vivant": "Indispensable à l'influx nerveux (pompe Na⁺/K⁺-ATPase) et à la pression artérielle ; hypertension en excès.", "niveau": "vital"},
            {"forme": "Na⁰ (Sodium métallique)", "etat": "Solide mou", "impact_vivant": "Explose au contact de l'eau ou de la salive en produisant soude caustique (NaOH) et H₂ enflammé.", "niveau": "mortel"},
            {"forme": "NaOH (Soude caustique)", "etat": "Solide / Solution", "impact_vivant": "Base forte saponifiant les graisses et liquéfiant les tissus biologiques.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Électrolyte extracellulaire majeur (~100 g). Génère les potentiels d'action des neurones et du cœur.",
            "microbes": "Les halophiles extrêmes accumulent des sels pour survivre dans des saumures saturées.",
            "plantes_animaux": "Vital pour les animaux ; toxique (stress salin) pour la plupart des plantes terrestres sauf les halophytes."
        },
        "nature": {
            "eau_air": "Na⁺ est le cation n°1 des océans (~10,8 g/L).",
            "geologie": "Feldspaths sodiques (albite) et immenses gisements d'halite (sel gemme NaCl).",
            "cycle": "Érosion continentale → océans → évaporites → tectonique."
        }
    },
    "Mg": {
        "formes": [
            {"forme": "Mg²⁺ (Ion magnésium)", "etat": "Ion", "impact_vivant": "Cofacteur de plus de 300 enzymes ; chaque molécule d'ATP active est liée à Mg²⁺.", "niveau": "vital"},
            {"forme": "Chlorophylle (Complexe Mg-porphyrine)", "etat": "Organométallique", "impact_vivant": "Atome central captant l'énergie lumineuse dans toutes les plantes vertes.", "niveau": "vital"},
            {"forme": "Mg⁰ (Ruban / poudre)", "etat": "Solide", "impact_vivant": "Brûle avec une flamme blanche UV intense impossible à éteindre à l'eau ou au CO₂.", "niveau": "neutre"},
            {"forme": "MgCl₂ (Saumure chaotropique, ex. Dallol)", "etat": "Sel concentré", "impact_vivant": "À très haute concentration, dénature les protéines et fixe une limite de la vie (barrière Dallol).", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Indispensable (~25 g) : synthèse d'ADN, relaxation musculaire, rythme cardiaque, os.",
            "microbes": "Stabilise les ribosomes et les membranes bactériennes ; limite chaotropique en saumures MgCl₂.",
            "plantes_animaux": "Sans magnésium, pas de chlorophylle et donc pas de photosynthèse oxygénique."
        },
        "nature": {
            "eau_air": "2e cation le plus abondant de l'eau de mer (~1,3 g/L).",
            "geologie": "Olivine, pyroxènes du manteau terrestre, dolomie (CaMg(CO₃)₂).",
            "cycle": "Altération des silicates magnésiens qui piègent aussi du CO₂."
        }
    },
    "Al": {
        "formes": [
            {"forme": "Al⁰ (Métal passivé Al₂O₃)", "etat": "Solide", "impact_vivant": "Inerte à pH neutre grâce à sa couche d'alumine ; non essentiel au vivant.", "niveau": "neutre"},
            {"forme": "Al³⁺ (Ion soluble en milieu acide)", "etat": "Ion", "impact_vivant": "Neurotoxique en cas d'insuffisance rénale ; toxique pour les racines des plantes en sol acide.", "niveau": "toxique"},
            {"forme": "Al(OH)₃ (Hydroxyde, adjuvants / antiacides)", "etat": "Gel", "impact_vivant": "Utilisé comme antiacide gastrique et adjuvant vaccinal (stimule la réponse immunitaire locale).", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "Aucun rôle biologique connu. Bien éliminé par les reins sains ; s'accumule en cas de dialyse non purifiée.",
            "microbes": "Les bactéries acidophiles tolèrent Al³⁺ via des pompes d'efflux.",
            "plantes_animaux": "Toxique pour les branchies des poissons lors des pluies acides ; le théier l'accumule naturellement."
        },
        "nature": {
            "eau_air": "Passivé instantanément par O₂ en Al₂O₃ ultra-dur (corindon, saphir, rubis).",
            "geologie": "Métal n°1 de la croûte terrestre (8,2 %) : bauxite, argiles, feldspaths.",
            "cycle": "Très peu mobile à pH neutre, libéré seulement par acidification des sols."
        }
    },
    "Si": {
        "formes": [
            {"forme": "SiO₂ amorphe / Acide silicique H₄SiO₄", "etat": "Solide / Dissous", "impact_vivant": "Bénéfique pour le collagène et les os ; squelette vitreux des diatomées et radiolaires.", "niveau": "vital"},
            {"forme": "Silice cristalline (Quartz en poussière)", "etat": "Aérosol", "impact_vivant": "Inhalée, détruit les macrophages pulmonaires : silicose mortelle et cancérigène.", "niveau": "toxique"},
            {"forme": "Silicones (Polysiloxanes)", "etat": "Polymère", "impact_vivant": "Très biocompatibles (implants médicaux, cathéters).", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "Traces bénéfiques (~1 g) dans les tissus conjonctifs, ongles, cheveux et artères.",
            "microbes": "Les diatomées marines bâtissent des coques en verre de silice (frustules) responsables de ~20 % de l'O₂ terrestre.",
            "plantes_animaux": "Les graminées (riz, bambou, prêle) déposent des phytolithes de silice contre les herbivores."
        },
        "nature": {
            "eau_air": "Peu réactif pur ; forme des silicates stables avec l'oxygène.",
            "geologie": "2e élément de la croûte (28 %) : quartz, sable, granites, basaltes.",
            "cycle": "Cycle de la silice couplé à l'érosion des continents et aux diatomées océaniques."
        }
    },
    "P": {
        "formes": [
            {"forme": "PO₄³⁻ (Phosphates, ADN, ATP, Os)", "etat": "Ion / Organique", "impact_vivant": "Monnaie énergétique universelle (ATP) et colonne vertébrale de l'ADN et des membranes (phospholipides).", "niveau": "vital"},
            {"forme": "P₄ (Phosphore blanc)", "etat": "Solide cireux", "impact_vivant": "S'enflamme spontanément à l'air ; brûlures profondes et nécrose hépatique/osseuse (« mâchoire phosphorée »).", "niveau": "mortel"},
            {"forme": "PH₃ (Phosphine) & Organophosphorés (Sarin, VX)", "etat": "Gaz / Liquide", "impact_vivant": "Bloque l'acétylcholinestérase (gaz neurotoxiques, pesticides) : paralysie respiratoire foudroyante.", "niveau": "mortel"},
        ],
        "vivant": {
            "humain": "~700 g dans le corps (85 % dans l'hydroxyapatite des os et dents, reste dans ATP/ADN).",
            "microbes": "Indispensable ; aucune forme de vie connue ne remplace le phosphore (l'hypothèse GFAJ-1 à l'arsenic a été réfutée).",
            "plantes_animaux": "Nutriment clé des engrais ; son excès provoque l'eutrophisation des lacs et mers."
        },
        "nature": {
            "eau_air": "P₄ brûle spontanément à l'air ; dans la nature, n'existe qu'en phosphates oxydés.",
            "geologie": "Apatite et roches phosphatées sédimentaires (ressource minière finie).",
            "cycle": "Cycle lent sans phase gazeuse majeure : roche → sol → vivant → sédiments marins."
        }
    },
    "S": {
        "formes": [
            {"forme": "Cystéine, Méthionine, Ponts disulfure (S–S)", "etat": "Organique", "impact_vivant": "Donne leur forme 3D aux protéines (kératine, insuline) et protège du stress oxydatif (glutathion).", "niveau": "vital"},
            {"forme": "H₂S (Sulfure d'hydrogène)", "etat": "Gaz", "impact_vivant": "Odeur d'œuf pourri à faible dose ; paralyse l'odorat puis bloque la respiration cellulaire comme le cyanure à haute dose. Messager cellulaire à traces.", "niveau": "mortel"},
            {"forme": "H₂SO₄ (Acide sulfurique)", "etat": "Liquide", "impact_vivant": "Déshydrate et carbonise instantanément les tissus organiques.", "niveau": "mortel"},
            {"forme": "SO₂ (Dioxyde de soufre)", "etat": "Gaz", "impact_vivant": "Irritant bronchique puissant, responsable des pluies acides ; conservateur (sulfites).", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "~140 g dans les protéines, cartilages, insuline et coenzyme A.",
            "microbes": "Moteur de la vie profonde : bactéries sulfato-réductrices et sulfo-oxydantes des fumeurs noirs.",
            "plantes_animaux": "Les vers géants Riftia des abysses vivent en symbiose avec des bactéries mangeuses de H₂S."
        },
        "nature": {
            "eau_air": "Volcans injectent SO₂ dans la stratosphère (refroidissement climatique temporaire).",
            "geologie": "Soufre natif volcanique, pyrite (FeS₂), gypse (CaSO₄·2H₂O).",
            "cycle": "Cycle biogéochimique très actif entre volcans, océans (DMS), microbes et sédiments."
        }
    },
    "Cl": {
        "formes": [
            {"forme": "Cl⁻ (Ion chlorure)", "etat": "Ion aqueux", "impact_vivant": "Vital : équilibre hydrique, transmission inhibitrice GABA dans le cerveau, acide gastrique HCl.", "niveau": "vital"},
            {"forme": "Cl₂ (Dichlore gazeux)", "etat": "Gaz jaune-vert", "impact_vivant": "Première arme chimique (1915) : forme HCl + HClO dans les poumons → œdème pulmonaire mortel.", "niveau": "mortel"},
            {"forme": "NaClO (Eau de Javel)", "etat": "Solution", "impact_vivant": "Désinfectant puissant ; mélangé à un acide, libère du Cl₂ mortel.", "niveau": "toxique"},
            {"forme": "Organochlorés (DDT, PCB, Dioxines)", "etat": "Organique", "impact_vivant": "Bioaccumulés dans les graisses, perturbateurs endocriniens et cancérigènes persistants.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Paradoxe parfait de la spéciation : Cl⁻ est indispensable chaque jour (sel), tandis que Cl₂ tue en quelques minutes.",
            "microbes": "Les neutrophiles fabriquent de l'acide hypochloreux (HClO, de la « Javel biologique ») pour tuer les bactéries.",
            "plantes_animaux": "Essentiel au photosystème II des plantes pour casser la molécule d'eau."
        },
        "nature": {
            "eau_air": "Anion n°1 des océans (~19,4 g/L) ; les CFC détruisent la couche d'ozone stratosphérique.",
            "geologie": "Halite (NaCl), sylvite (KCl).",
            "cycle": "Océans ↔ embruns marins ↔ évaporites."
        }
    },
    "K": {
        "formes": [
            {"forme": "K⁺ (Ion potassium)", "etat": "Ion aqueux", "impact_vivant": "Cation intracellulaire majeur : règle le rythme cardiaque et l'influx nerveux. Une injection IV directe de KCl arrête le cœur.", "niveau": "vital"},
            {"forme": "K⁰ (Potassium métallique)", "etat": "Solide mou", "impact_vivant": "S'enflamme et explose instantanément au contact de l'eau avec flamme violette.", "niveau": "mortel"},
            {"forme": "⁴⁰K (Potassium-40 naturel)", "etat": "Isotope radioactif", "impact_vivant": "Source n°1 de radioactivité naturelle interne du corps humain (~4 400 désintégrations/seconde).", "niveau": "neutre"},
        ],
        "vivant": {
            "humain": "~140 g. L'hypokaliémie comme l'hyperkaliémie provoquent des troubles mortels du rythme cardiaque.",
            "microbes": "Maintient la pression osmotique interne de toutes les cellules.",
            "plantes_animaux": "Macro-nutriment NPK essentiel : ouvre et ferme les stomates des feuilles."
        },
        "nature": {
            "eau_air": "S'oxyde en secondes à l'air en superoxyde KO₂ (utilisé pour régénérer l'O₂ des sous-marins).",
            "geologie": "Feldspaths potassiques, micas, potasse (sylvite).",
            "cycle": "Altération des roches → sols → plantes ; source de chaleur radiogénique terrestre (⁴⁰K)."
        }
    },
    "Ca": {
        "formes": [
            {"forme": "Ca²⁺ (Signalisation cellulaire)", "etat": "Ion", "impact_vivant": "Déclencheur universel : contraction musculaire, libération des neurotransmetteurs, coagulation sanguine.", "niveau": "vital"},
            {"forme": "Ca₁₀(PO₄)₆(OH)₂ (Hydroxyapatite)", "etat": "Biominéral", "impact_vivant": "Charpente minérale des os et des dents (~1 kg de calcium chez l'humain).", "niveau": "vital"},
            {"forme": "CaCO₃ (Calcaire, Coquilles, Coraux)", "etat": "Minéral", "impact_vivant": "Squelettes externes des mollusques, coraux et coccolithophores.", "niveau": "vital"},
            {"forme": "CaO (Chaux vive)", "etat": "Solide", "impact_vivant": "Réagit exothermiquement avec l'eau et brûle gravement les yeux et la peau.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Minéral le plus abondant du corps (~1,1 kg). Régulé finement par la parathormone et la vitamine D.",
            "microbes": "Les cyanobactéries précipitent le CaCO₃ (stromatolithes depuis 3,5 Ga).",
            "plantes_animaux": "Cimente les parois cellulaires végétales et bâtit les récifs coralliens."
        },
        "nature": {
            "eau_air": "Règle la dureté de l'eau et le tampon carbonaté des océans.",
            "geologie": "5e élément de la croûte (4,15 %) : calcaire, marbre, gypse, plagioclases.",
            "cycle": "Couplé au cycle du carbone via la précipitation des carbonates marins."
        }
    },
    "Ti": {
        "formes": [
            {"forme": "Ti⁰ (Alliages médicaux passivés TiO₂)", "etat": "Solide", "impact_vivant": "Biocompatibilité exceptionnelle : l'os fusionne directement dessus (ostéointégration des prothèses et implants dentaires).", "niveau": "medical"},
            {"forme": "TiO₂ (Dioxyde de titane, nanoparticules E171)", "etat": "Poudre / Nano", "impact_vivant": "Filtre UV minéral ; interdit en alimentaire en Europe (E171) par précaution génotoxique en forme nano.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Non essentiel mais remarquablement toléré sous forme métallique massive.",
            "microbes": "TiO₂ sous UV génère des radicaux photocatalytiques détruisant les bactéries.",
            "plantes_animaux": "Peu absorbé par les racines car très insoluble."
        },
        "nature": {
            "eau_air": "Résiste presque parfaitement à l'eau de mer et à la corrosion grâce au film de TiO₂.",
            "geologie": "9e élément de la croûte : ilménite (FeTiO₃) et rutile (TiO₂).",
            "cycle": "Très immobile dans les sols ; reste piégé dans les minéraux lourds des sables."
        }
    },
    "Cr": {
        "formes": [
            {"forme": "Cr(VI) — Chromates (CrO₄²⁻)", "etat": "Ion", "impact_vivant": "Cancérigène avéré, mutagène et très toxique (traverse les membranes cellulaires via les transporteurs de sulfates).", "niveau": "mortel"},
            {"forme": "Cr(III) — Chrome trivalent", "etat": "Ion", "impact_vivant": "Beaucoup moins toxique ; longtemps cru essentiel au métabolisme du glucose (débattu aujourd'hui).", "niveau": "neutre"},
            {"forme": "Cr⁰ (Acier inoxydable)", "etat": "Alliage", "impact_vivant": "Inerte grâce à la couche passive Cr₂O₃ (sauf allergies de contact).", "niveau": "neutre"},
        ],
        "vivant": {
            "humain": "Cas d'école d'état d'oxydation : Cr(III) est peu absorbé, alors que Cr(VI) détruit l'ADN (scandale Hinkley / Erin Brockovich).",
            "microbes": "Certaines bactéries (Pseudomonas, Shewanella) dépolluent en réduisant Cr(VI) en Cr(III) insoluble.",
            "plantes_animaux": "Cr(VI) inhibe fortement la croissance végétale et s'accumule dans les racines."
        },
        "nature": {
            "eau_air": "Cr(III) précipite en milieu neutre ; Cr(VI) reste très mobile dans les nappes phréatiques.",
            "geologie": "Chromite (FeCr₂O₄) dans les roches ultramafiques.",
            "cycle": "Passages redox naturels entre Cr(III) et Cr(VI) en présence d'oxydes de manganèse."
        }
    },
    "Fe": {
        "formes": [
            {"forme": "Fe²⁺/Fe³⁺ dans l'hème (Hémoglobine, Myoglobine)", "etat": "Complexe organométallique", "impact_vivant": "Transporte l'oxygène dans le sang et alimente les cytochromes respiratoires.", "niveau": "vital"},
            {"forme": "Fe²⁺ libre en excès (Réaction de Fenton)", "etat": "Ion", "impact_vivant": "Catalyse des radicaux •OH destructeurs (hémochromatose, intoxication aiguë chez l'enfant).", "niveau": "toxique"},
            {"forme": "Fe₃O₄ (Magnétite biogénique)", "etat": "Nanocristal", "impact_vivant": "Boussole interne des bactéries magnétotactiques et probablement d'oiseaux migrateurs.", "niveau": "vital"},
            {"forme": "Fe₂O₃ (Rouille / Hématite)", "etat": "Oxyde", "impact_vivant": "Forme insoluble dans l'eau oxygénée, obligeant les microbes à sécréter des sidérophores pour le capter.", "niveau": "neutre"},
        ],
        "vivant": {
            "humain": "~4 g de fer (70 % dans l'hémoglobine). La carence (anémie) est la déficience nutritionnelle n°1 mondiale.",
            "microbes": "Les clusters Fer-Soufre (Fe–S) sont peut-être les catalyseurs originels de la vie près des fumeurs hydrothermaux.",
            "plantes_animaux": "Essentiel à la synthèse de chlorophylle ; limite la productivité du phytoplancton dans l'océan Austral."
        },
        "nature": {
            "eau_air": "S'oxyde à l'air humide en rouille (4 Fe + 3 O₂ + x H₂O → 2 Fe₂O₃·xH₂O).",
            "geologie": "Élément n°1 de la planète Terre en masse (noyau liquide générant le champ magnétique protecteur).",
            "cycle": "Poussières sahariennes riches en fer fertilisent l'Atlantique et l'Amazonie."
        }
    },
    "Cu": {
        "formes": [
            {"forme": "Cu⁺/Cu²⁺ (Enzymes redox, Hémocyanine)", "etat": "Ion / Complexe", "impact_vivant": "Vital (cytochrome c oxydase, superoxyde dismutase) ; sang bleu des poulpes et limules.", "niveau": "vital"},
            {"forme": "Cu⁰ (Surfaces en cuivre)", "etat": "Solide", "impact_vivant": "Effet oligodynamique antimicrobien : tue bactéries et virus par contact en quelques heures.", "niveau": "medical"},
            {"forme": "CuSO₄ (Sulfate de cuivre / Bouillie bordelaise)", "etat": "Sel", "impact_vivant": "Fongicide puissant ; toxique pour les poissons, algues et le foie (maladie de Wilson en surcharge).", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "~80 mg. Indispensable au système nerveux, aux vaisseaux et à la mélanine ; toxique en surcharge génétique (Wilson).",
            "microbes": "Très toxique à dose modérée par génération de radicaux libres (antimicrobien naturel).",
            "plantes_animaux": "Transporteur d'oxygène (hémocyanine bleue) chez les mollusques et arthropodes."
        },
        "nature": {
            "eau_air": "S'oxyde lentement en vert-de-gris protecteur (carbonate basique de cuivre).",
            "geologie": "Cuivre natif, chalcopyrite (CuFeS₂), malachite, azurite.",
            "cycle": "Gisements hydrothermaux → érosion → sols et océans."
        }
    },
    "Zn": {
        "formes": [
            {"forme": "Zn²⁺ (Doigts de zinc, >300 enzymes)", "etat": "Ion", "impact_vivant": "Indispensable à la lecture de l'ADN, l'immunité, le goût, l'odorat et la cicatrisation.", "niveau": "vital"},
            {"forme": "ZnO (Oxyde de zinc)", "etat": "Poudre / Crème", "impact_vivant": "Apaisant cutané et filtre UV minéral sûr ; fumées de soudure provoquent la « fièvre des fondeurs ».", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "~2,3 g. Carence = retard de croissance, perte de goût/odorat et baisse immunitaire.",
            "microbes": "Nécessaire aux métallo-bêta-lactamases (résistance aux antibiotiques).",
            "plantes_animaux": "Essentiel à l'auxine végétale ; très toxique pour les poissons en excès."
        },
        "nature": {
            "eau_air": "Se protège par une couche de carbonate basique (galvanisation anti-rouille de l'acier).",
            "geologie": "Sphalérite (ZnS).",
            "cycle": "Fumeurs noirs hydrothermaux et altération des sulfures."
        }
    },
    "As": {
        "formes": [
            {"forme": "As(III) — Arsénite (As₂O₃)", "etat": "Oxyde / Ion", "impact_vivant": "Poison historique (« poudre de succession ») : bloque les enzymes à soufre (pyruvate déshydrogénase).", "niveau": "mortel"},
            {"forme": "As(V) — Arséniate (AsO₄³⁻)", "etat": "Ion", "impact_vivant": "Imite le phosphate (PO₄³⁻) et découple la production d'ATP ; cancérigène chronique (eau potable contaminée).", "niveau": "mortel"},
            {"forme": "AsH₃ (Arsine)", "etat": "Gaz", "impact_vivant": "Gaz extrêmement toxique détruisant massivement les globules rouges (hémolyse).", "niveau": "mortel"},
            {"forme": "Arsénobétaïne (Poissons / Crustacés)", "etat": "Organoarsenic", "impact_vivant": "Forme organique quasi non toxique éliminée intacte dans les urines !", "niveau": "neutre"},
            {"forme": "Trioxyde d'arsenic (Trisenox)", "etat": "Médicament", "impact_vivant": "Traitement de référence guérissant >90 % des leucémies aiguës promyélocytaires !", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "Emblème absolu de la forme chimique : l'arsénite tue, l'arsénobétaïne de crevette est inoffensive, et As₂O₃ guérit une leucémie.",
            "microbes": "Certaines bactéries extrémophiles respirent l'arséniate (As(V) → As(III)) pour produire leur énergie.",
            "plantes_animaux": "La fougère Pteris vittata hyperaccumule l'arsenic (phytoremédiation des sols pollués)."
        },
        "nature": {
            "eau_air": "Lessivage naturel des sédiments himalayens contamine les puits du Bangladesh et du Bengale.",
            "geologie": "Arsénopyrite (FeAsS), réalgar (As₄S₄), orpiment (As₂S₃).",
            "cycle": "Volcanisme, altération de sulfures et méthylation bactérienne."
        }
    },
    "Se": {
        "formes": [
            {"forme": "Sélénocystéine (21e acide aminé)", "etat": "Organique", "impact_vivant": "Indispensable aux glutathion peroxydases (bouclier antioxydant) et aux hormones thyroïdiennes.", "niveau": "vital"},
            {"forme": "SeO₃²⁻ / H₂Se (Sélénite, Séléniure d'hydrogène)", "etat": "Ion / Gaz", "impact_vivant": "Fenêtre biologique très étroite : essentiel à 55 µg/j, toxique (sélénose : chute cheveux/ongles, haleine d'ail) dès >400 µg/j.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Oligo-élément vital à fenêtre très étroite (carence = maladie de Keshan cardiaque ; excès = sélénose).",
            "microbes": "Bactéries réduisent les sélénates toxiques en nanoparticules de sélénium rouge élémentaire.",
            "plantes_animaux": "La noix du Brésil concentre le sélénium ; certaines plantes (Astragalus) empoisonnent le bétail."
        },
        "nature": {
            "eau_air": "Très inégalement réparti dans les sols mondiaux.",
            "geologie": "Associé aux minerais de soufre et de cuivre.",
            "cycle": "Volatilisation biologique (diméthylséléniure) des océans vers les continents."
        }
    },
    "Br": {
        "formes": [
            {"forme": "Br⁻ (Ion bromure)", "etat": "Ion", "impact_vivant": "Reconnu essentiel depuis 2014 (McCall et al., Cell) : cofacteur indispensable à l'assemblage du collagène IV des tissus !", "niveau": "vital"},
            {"forme": "Br₂ (Dibrome liquide)", "etat": "Liquide rouge", "impact_vivant": "Très corrosif, vapeurs suffocantes brûlant poumons et peau.", "niveau": "mortel"},
            {"forme": "Retardateurs de flamme bromés (PBDE)", "etat": "Organobromé", "impact_vivant": "Perturbateurs thyroïdiens persistants.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "28e élément prouvé essentiel chez les animaux (liaisons sulfilimine du collagène IV).",
            "microbes": "Les algues marines produisent des milliers de molécules bromées (défense chimique).",
            "plantes_animaux": "Les murex marins synthétisaient la pourpre de Tyr (dibromoindigo)."
        },
        "nature": {
            "eau_air": "Seul non-métal liquide à 20 °C ; abondant dans l'eau de mer (~65 mg/L).",
            "geologie": "Saumures de la mer Morte et dépôts évaporitiques.",
            "cycle": "Océans → bromoforme algale → atmosphère (participe à la chimie de l'ozone)."
        }
    },
    "Tc": {
        "formes": [
            {"forme": "⁹⁹ᵐTc (Pertechnétate — Médecine nucléaire)", "etat": "Complexe radioactif", "impact_vivant": "Émetteur gamma pur à demi-vie 6 h : utilisé dans ~80 % des scintigraphies médicales mondiales (cœur, os, cerveau).", "niveau": "medical"},
            {"forme": "⁹⁹Tc (Déchet fission, 211 000 ans)", "etat": "Ion TcO₄⁻", "impact_vivant": "Radiotoxique (émetteur bêta) et très mobile dans les eaux souterraines.", "niveau": "radiotoxique"},
        ],
        "vivant": {
            "humain": "Premier élément artificiel (1937) ; sauve des millions de diagnostics chaque année sous forme ⁹⁹ᵐTc.",
            "microbes": "Des bactéries (Geobacter, Shewanella) réduisent Tc(VII) soluble en Tc(IV)O₂ insoluble pour confiner la pollution.",
            "plantes_animaux": "TcO₄⁻ imite l'iodure et s'accumule dans la thyroïde et les algues brunes."
        },
        "nature": {
            "eau_air": "N'existe qu'à l'état d'infimes traces naturelles (fission spontanée de l'uranium).",
            "geologie": "Produit en réacteurs nucléaires ; détecté dans les spectres d'étoiles géantes rouges (preuve de nucléosynthèse stellaire).",
            "cycle": "Artificiel (rejets contrôlés et déchets nucléaires)."
        }
    },
    "Ag": {
        "formes": [
            {"forme": "Ag⁺ / Nanoparticules d'argent", "etat": "Ion / Nano", "impact_vivant": "Puissant bactéricide (pansements brûlés, cathéters) ; en ingestion chronique, colore la peau en bleu-gris irréversible (argyrie).", "niveau": "medical"},
            {"forme": "Ag⁰ (Métal massif)", "etat": "Solide", "impact_vivant": "Quasi inerte pour l'humain.", "niveau": "neutre"},
        ],
        "vivant": {
            "humain": "Non essentiel, faible toxicité aiguë mais argyrie esthétique permanente en excès.",
            "microbes": "Ag⁺ perce les membranes bactériennes et bloque la respiration microbienne.",
            "plantes_animaux": "Très toxique pour les organismes aquatiques (poissons, invertébrés) en ions libres."
        },
        "nature": {
            "eau_air": "Ne s'oxyde pas à l'air pur mais noircit au contact du H₂S (formation d'Ag₂S).",
            "geologie": "Argent natif et argentite (Ag₂S).",
            "cycle": "Piégé rapidement par les sulfures et la matière organique dans les sédiments."
        }
    },
    "Cd": {
        "formes": [
            {"forme": "Cd²⁺ (Ion cadmium / Fumée de tabac)", "etat": "Ion / Aérosol", "impact_vivant": "Demi-vie biologique de 10–30 ans dans les reins ! Provoque ostéomalacie douloureuse (maladie Itaï-Itaï), insuffisance rénale et cancers.", "niveau": "mortel"},
            {"forme": "CdSe / CdTe (Quantum dots)", "etat": "Nanocristal", "impact_vivant": "Toxique si la coque protectrice se dégrade et relargue Cd²⁺.", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Métal lourd purement toxique qui mime Zn²⁺ et Ca²⁺. Principale source non professionnelle : le tabac.",
            "microbes": "Surprise biologique : une diatomée marine (Thalassiosira weissflogii) utilise Cd²⁺ dans son anhydrase carbonique quand le zinc manque !",
            "plantes_animaux": "Très absorbé par le riz, le cacao et le tabac ; bioaccumulé chez les mollusques."
        },
        "nature": {
            "eau_air": "Mobile en milieu acide, piégé par les sulfures en anoxie.",
            "geologie": "Sous-produit des minerais de zinc (greenockite CdS).",
            "cycle": "Activités minières, engrais phosphatés et incinération."
        }
    },
    "I": {
        "formes": [
            {"forme": "I⁻ (Iodure — Hormones thyroïdiennes T3/T4)", "etat": "Ion", "impact_vivant": "Élément le plus lourd universellement essentiel chez l'humain : règle le métabolisme et le développement cérébral fœtal.", "niveau": "vital"},
            {"forme": "I₂ / Povidone iodée (Bétadine)", "etat": "Solide / Complexe", "impact_vivant": "Antiseptique chirurgical majeur ; vapeurs violettes irritantes.", "niveau": "medical"},
            {"forme": "¹³¹I (Iode-131 radioactif, 8 jours)", "etat": "Isotope", "impact_vivant": "Se concentre dans la thyroïde (cancer post-Tchernobyl si non saturée par KI stable) ; utilisé aussi en radiothérapie ciblée.", "niveau": "radiotoxique"},
        ],
        "vivant": {
            "humain": "Carence = goitre et retard mental évitable (sel iodé). L'iode stable KI protège la thyroïde en cas d'accident nucléaire.",
            "microbes": "Antioxydant primordial chez les algues brunes (laminaires) qui le concentrent 30 000×.",
            "plantes_animaux": "Indispensable à la métamorphose des amphibiens (têtards → grenouilles)."
        },
        "nature": {
            "eau_air": "Les algues libèrent du CH₃I et I₂ qui ensemencent les nuages côtiers.",
            "geologie": "Concentré dans les saumures marines et gisements de nitrates chiliens.",
            "cycle": "Océan → algues → atmosphère → pluies → continents."
        }
    },
    "Xe": {
        "formes": [
            {"forme": "Xe (Gaz noble pur en mélange O₂/Xe)", "etat": "Gaz", "impact_vivant": "Anesthésiant général quasi idéal ! Bloque les récepteurs NMDA du cerveau par interaction physique dans leurs poches hydrophobes, sans toxicité organique.", "niveau": "medical"},
            {"forme": "¹²⁹Xe hyperpolarisé (IRM pulmonaire)", "etat": "Gaz", "impact_vivant": "Permet de filmer en direct la ventilation et les échanges gazeux dans les alvéoles pulmonaires.", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "Preuve spectaculaire qu'un gaz chimiquement « inerte » peut agir puissamment sur le cerveau humain (anesthésie et neuroprotection).",
            "microbes": "Peut inhiber certaines protéines membranaires sous pression.",
            "plantes_animaux": "Anesthésie aussi les mammifères, insectes et nématodes."
        },
        "nature": {
            "eau_air": "Gaz très rare dans l'air (0,087 ppm), dense (4,5× plus lourd que l'air).",
            "geologie": "Peut former des oxydes/fluorures (XeF₄) en labo ; « paradoxe du xénon manquant » dans l'atmosphère terrestre.",
            "cycle": "Fission de l'uranium/plutonium et dégazage mantellique."
        }
    },
    "La": {
        "formes": [
            {"forme": "La³⁺ (Cofacteur bactérien XoxF)", "etat": "Ion", "impact_vivant": "Découverte majeure (2011) : utilisé comme métal catalytique essentiel par des bactéries méthanotrophes !", "niveau": "vital"},
            {"forme": "La₂(CO₃)₃ (Carbonate de lanthane)", "etat": "Médicament", "impact_vivant": "Chélateur de phosphates prescrit en insuffisance rénale chronique.", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "Non essentiel ; bloque les canaux calciques à forte dose, utilisé en médicament oral peu absorbé.",
            "microbes": "Les bactéries Methylacidiphilum (volcans acides) ne survivent pas sans lanthane ou cérium (protéine lanmoduline).",
            "plantes_animaux": "Stimule parfois la croissance à micro-doses, toxique en excès."
        },
        "nature": {
            "eau_air": "Métal tendre qui s'oxyde vite à l'air et réagit avec l'eau chaude.",
            "geologie": "Monazite et bastnäsite (terres rares).",
            "cycle": "Érosion des roches ignées, recyclage industriel croissant."
        }
    },
    "Gd": {
        "formes": [
            {"forme": "Gd³⁺ chélaté macrocyclique (Produit de contraste IRM)", "etat": "Complexe médical", "impact_vivant": "Fortement paramagnétique : illumine tumeurs et vaisseaux en IRM chez des millions de patients.", "niveau": "medical"},
            {"forme": "Gd³⁺ libre (non chélaté)", "etat": "Ion", "impact_vivant": "Très toxique : a exactement le même rayon ionique que Ca²⁺ et bloque les canaux calciques (fibrose néphrogénique systémique si reins défaillants).", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Illustration parfaite de la chélation : libre il est toxique, enfermé dans une cage moléculaire il est un outil d'imagerie indispensable.",
            "microbes": "Rejeté dans les rivières via les urines après IRM (« anomalie en gadolinium » anthropique).",
            "plantes_animaux": "S'accumule peu mais sert de traceur des eaux usées urbaines."
        },
        "nature": {
            "eau_air": "Ferromagnétique en dessous de 20 °C (effet magnétocalorique).",
            "geologie": "Monazite, bastnäsite.",
            "cycle": "Désormais un marqueur anthropocène mesurable dans presque tous les fleuves d'Europe."
        }
    },
    "W": {
        "formes": [
            {"forme": "WO₄²⁻ (Tungstate — Enzymes d'archées)", "etat": "Ion", "impact_vivant": "Élément le plus lourd (Z=74) connu à jouer un rôle biologique naturel : indispensable aux archées hyperthermophiles (>100 °C) où il remplace le molybdène !", "niveau": "vital"},
            {"forme": "WC + Co (Carbure de tungstène-cobalt)", "etat": "Poussière", "impact_vivant": "L'inhalation de poussières mixtes W-Co cause une pneumopathie grave (« maladie des métaux durs »).", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Non essentiel ; inhibe les enzymes à molybdène en excès.",
            "microbes": "Pyrococcus furiosus (archée des sources à 100 °C) dépend strictement du tungstène.",
            "plantes_animaux": "Toxique pour les plantes en compétition avec le molybdène."
        },
        "nature": {
            "eau_air": "Point de fusion le plus élevé de tous les métaux (3 422 °C) ; très résistant à la corrosion.",
            "geologie": "Wolframite et scheelite.",
            "cycle": "Sources hydrothermales profondes (où W est plus disponible que Mo)."
        }
    },
    "Pt": {
        "formes": [
            {"forme": "Pt⁰ (Métal pur / Électrodes pacemakers)", "etat": "Solide", "impact_vivant": "Extrêmement inerte et biocompatible (implants cardiaques et cochléaires).", "niveau": "medical"},
            {"forme": "Cisplatine [Pt(NH₃)₂Cl₂] / Carboplatine", "etat": "Complexe médical", "impact_vivant": "Chimiothérapie majeure : ponte l'ADN des cellules cancéreuses pour bloquer leur division (guérison >90 % du cancer du testicule).", "niveau": "medical"},
            {"forme": "Sels halogénés de platine (Chloroplatinates)", "etat": "Sels", "impact_vivant": "Allergènes respiratoires puissants (platinose professionnelle).", "niveau": "toxique"},
        ],
        "vivant": {
            "humain": "Métal noble inerte seul, arme anticancéreuse vitale sous forme cisplatine (mais néphro- et ototoxique).",
            "microbes": "Le cisplatine a été découvert par hasard en 1965 car une électrode de Pt bloquait la division d'E. coli !",
            "plantes_animaux": "Les pots catalytiques dispersent des traces de Pt le long des routes."
        },
        "nature": {
            "eau_air": "Inattaquable par l'air, l'eau et la plupart des acides (sauf l'eau régale HCl + HNO₃).",
            "geologie": "Très rare dans la croûte ; riche dans les astéroïdes et le complexe du Bushveld.",
            "cycle": "Quasi inerte géochimiquement."
        }
    },
    "Au": {
        "formes": [
            {"forme": "Au⁰ (Or métallique / Feuille alimentaire E175)", "etat": "Solide", "impact_vivant": "Biologiquement inerte : traverse le tube digestif sans être absorbé (utilisé en dentisterie).", "niveau": "neutre"},
            {"forme": "Sels d'or (Auranofine)", "etat": "Complexe médical", "impact_vivant": "Utilisés contre la polyarthrite rhumatoïde (chrysothérapie) ; toxicité rénale possible.", "niveau": "medical"},
            {"forme": "Nanoparticules d'or", "etat": "Colloïde rouge", "impact_vivant": "Tests rapides (bandelettes COVID/grossesse) et photothermie expérimentale contre tumeurs.", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "Inerte sous forme massive ; seule l'eau régale ou le cyanure le dissout.",
            "microbes": "La bactérie Cupriavidus metallidurans précipite l'or toxique dissous (Au³⁺) en minuscules pépites d'or pur !",
            "plantes_animaux": "Certains eucalyptus australiens remontent des traces d'or dans leurs feuilles au-dessus des gisements."
        },
        "nature": {
            "eau_air": "Ne rouille jamais, ne s'oxyde pas à l'air.",
            "geologie": "Or natif dans les veines de quartz et placers alluviaux.",
            "cycle": "Formé lors des fusions d'étoiles à neutrons ; concentré par fluides hydrothermaux et microbes."
        }
    },
    "Hg": {
        "formes": [
            {"forme": "CH₃Hg⁺ (Méthylmercure)", "etat": "Organométallique", "impact_vivant": "Le plus redoutable : traverse la barrière hémato-encéphalique et placentaire, bioaccumulé dans les grands poissons (catastrophe de Minamata).", "niveau": "mortel"},
            {"forme": "(CH₃)₂Hg (Diméthylmercure)", "etat": "Liquide volatil", "impact_vivant": "Un des poisons les plus foudroyants connus : 2 gouttes traversent les gants en latex et tuent par dégénérescence cérébrale en quelques mois.", "niveau": "mortel"},
            {"forme": "Hg⁰ (Vapeurs de mercure)", "etat": "Gaz / Liquide", "impact_vivant": "Inhalé, atteint le cerveau (« fou comme un chapelier ») ; avalé liquide, peu absorbé par l'intestin.", "niveau": "toxique"},
            {"forme": "Hg²⁺ (Sels inorganiques, HgCl₂)", "etat": "Sel", "impact_vivant": "Détruit violemment les reins et le tube digestif.", "niveau": "mortel"},
        ],
        "vivant": {
            "humain": "Purement toxique : bloque les groupes thiols (-SH) et sélénols (-SeH) des enzymes cérébrales et rénales.",
            "microbes": "Les bactéries sulfato-réductrices transforment Hg²⁺ en méthylmercure qui entre dans la chaîne alimentaire ; d'autres (gène merA) le détoxifient.",
            "plantes_animaux": "Bioamplification massive : plancton → petits poissons → thons, espadons, dauphins."
        },
        "nature": {
            "eau_air": "Seul métal liquide à 20 °C ; s'évapore lentement et voyage globalement jusqu'en Arctique.",
            "geologie": "Cinabre rouge vif (HgS), très peu soluble.",
            "cycle": "Volcans + combustion charbon + orpaillage → atmosphère → océans → méthylation bactérienne."
        }
    },
    "Tl": {
        "formes": [
            {"forme": "Tl⁺ (Sels de thallium, inodores/insipides)", "etat": "Ion", "impact_vivant": "« Poison du poisonneur » : imite parfaitement l'ion K⁺, pénètre toutes les cellules, détruit nerfs et follicules pileux (alopécie totale caractéristique).", "niveau": "mortel"},
            {"forme": "²⁰¹Tl (Thallium-201 médical)", "etat": "Isotope", "impact_vivant": "Utilisé à doses infimes en scintigraphie cardiaque (car il imite le potassium dans le muscle du cœur).", "niveau": "medical"},
        ],
        "vivant": {
            "humain": "Mortel dès ~1 g ; antidote spécifique : le Bleu de Prusse qui piège Tl⁺ dans l'intestin.",
            "microbes": "Inhibe les enzymes dépendantes du potassium.",
            "plantes_animaux": "Utilisé autrefois comme mort-aux-rats (désormais interdit presque partout)."
        },
        "nature": {
            "eau_air": "S'oxyde en croûte gris-bleu toxique à l'air humide.",
            "geologie": "Traces dans les minerais sulfurés de zinc, plomb et potasse.",
            "cycle": "Relargage par cimenteries et fonderies."
        }
    },
    "Pb": {
        "formes": [
            {"forme": "Pb²⁺ (Peintures céruse, vieilles canalisations)", "etat": "Ion / Oxyde", "impact_vivant": "Saturnisme : imite Ca²⁺ et Zn²⁺, bloque la synthèse de l'hème, endommage irréversiblement le cerveau des enfants (perte de QI).", "niveau": "mortel"},
            {"forme": "Pb(C₂H₅)₄ (Plomb tétraéthyle — ex-essence)", "etat": "Organométallique", "impact_vivant": "Traverse la peau et le cerveau ; son interdiction mondiale a fait chuter le plomb sanguin humain de >80 %.", "niveau": "mortel"},
            {"forme": "Pb⁰ (Blindage anti-radiations)", "etat": "Solide dense", "impact_vivant": "Protège des rayons X et gamma (tabliers de radiologie) tant qu'il n'est pas ingéré ni inhalé.", "niveau": "neutre"},
        ],
        "vivant": {
            "humain": "Aucun seuil d'innocuité connu (OMS). Stocké dans les os pendant des décennies à la place du calcium.",
            "microbes": "Certaines bactéries précipitent Pb²⁺ en phosphates insolubles pour survivre.",
            "plantes_animaux": "Intoxication massive des oiseaux d'eau avalant des plombs de chasse."
        },
        "nature": {
            "eau_air": "Forme une couche protectrice de carbonate dans les eaux dures, mais se dissout en eau douce/acide.",
            "geologie": "Galène (PbS) ; produit final stable des chaînes radioactives de l'uranium et du thorium.",
            "cycle": "Contamination atmosphérique historique visible dans les glaces du Groenland depuis l'Empire romain."
        }
    },
    "Po": {
        "formes": [
            {"forme": "²¹⁰Po (Polonium-210, émetteur alpha pur)", "etat": "Isotope radioactif", "impact_vivant": "Environ 250 000× plus toxique que le cyanure en masse ! Quelques microgrammes ingérés détruisent moelle osseuse et organes par irradiation alpha intense (affaire Litvinenko 2006).", "niveau": "radiotoxique"},
        ],
        "vivant": {
            "humain": "Sans danger derrière une feuille de papier (alphas arrêtés), mais foudroyant une fois ingéré ou inhalé (présent à l'état de traces dans la fumée de tabac).",
            "microbes": "Inactif chimiquement en traces mais stérilisant par radiolyse à haute activité.",
            "plantes_animaux": "Les feuilles de tabac piègent le ²¹⁰Pb/²¹⁰Po atmosphérique issu du radon."
        },
        "nature": {
            "eau_air": "Issu de la chaîne de désintégration naturelle de l'uranium-238.",
            "geologie": "Traces infimes dans la pechblende (~0,1 mg par tonne de minerai).",
            "cycle": "Descendant court du radon-222 atmosphérique."
        }
    },
    "Rn": {
        "formes": [
            {"forme": "²²²Rn (Gaz radon naturel)", "etat": "Gaz radioactif", "impact_vivant": "2e cause de cancer du poumon après le tabac ! Incolore et inodore, ses descendants solides (Po, Bi, Pb) se collent aux bronches et irradient en alpha.", "niveau": "radiotoxique"},
        ],
        "vivant": {
            "humain": "S'accumule dans les caves et maisons mal ventilées sur sols granitiques ; la simple aération divise le risque.",
            "microbes": "Gaz inerte chimiquement, radiotoxique uniquement par ses descendants.",
            "plantes_animaux": "Même exposition pulmonaire chez les mammifères fouisseurs."
        },
        "nature": {
            "eau_air": "Gaz noble le plus dense naturel (8× plus lourd que l'air), demi-vie 3,82 jours.",
            "geologie": "Émane en continu des granites, schistes et sols riches en uranium/radium.",
            "cycle": "Croûte granitique → fissures → air ambiant → désintégration rapide."
        }
    },
    "U": {
        "formes": [
            {"forme": "UO₂²⁺ (Ion uranyle — Toxicité chimique)", "etat": "Ion", "impact_vivant": "Même appauvri (peu radioactif), l'uranium est un métal lourd fortement néphrotoxique (détruit les tubules rénaux).", "niveau": "toxique"},
            {"forme": "²³⁵U / ²³⁸U (Aérosols radioactifs)", "etat": "Oxyde / Métal", "impact_vivant": "Irradiation alpha interne chronique des poumons et des os si inhalé.", "niveau": "radiotoxique"},
        ],
        "vivant": {
            "humain": "Double danger : toxicité chimique rénale (dominante à court terme) + radiotoxicité alpha.",
            "microbes": "Les bactéries Geobacter sulfurreducens « respirent » l'uranium soluble U(VI) et le transforment en uraninite U(IV) solide insoluble (bioremédiation) !",
            "plantes_animaux": "Absorbé par certaines plantes en zones minières ; le champignon Radiotrophic résiste à des doses élevées."
        },
        "nature": {
            "eau_air": "Très mobile dans l'eau oxygénée (UO₂²⁺), précipite en milieu réducteur.",
            "geologie": "Uraninite / pechblende (UO₂) ; sa désintégration chauffe le manteau terrestre et alimente la tectonique des plaques.",
            "cycle": "Gisements roll-front créés par les bactéries réductrices."
        }
    },
    "Pu": {
        "formes": [
            {"forme": "²³⁹PuO₂ (Particules de plutonium)", "etat": "Oxyde radioactif", "impact_vivant": "Radiotoxique extrême par inhalation : les particules restent piégées dans les poumons puis migrent vers le foie et les os (demi-vie 24 110 ans).", "niveau": "radiotoxique"},
        ],
        "vivant": {
            "humain": "Étudié en radiobiologie (dont des expériences humaines tristement célèbres de 1945–1947). Se lie à la transferrine comme le fer.",
            "microbes": "Deinococcus radiodurans survit à des doses de radiation 1 000× mortelles pour l'humain.",
            "plantes_animaux": "Peu absorbé par les racines mais persistant dans les sédiments contaminés."
        },
        "nature": {
            "eau_air": "Chimie complexe : peut exister sous 4 états d'oxydation (+3, +4, +5, +6) en même temps en solution !",
            "geologie": "Quasi exclusivement artificiel (réacteurs nucléaires et essais atmosphériques 1945–1980).",
            "cycle": "Piégé dans les argiles et matières organiques des sols."
        }
    },
}

def generer_fiche_defaut(z, sym, nom, fam, etat, en, radio, statut, demi_vie):
    """Génère une fiche scientifiquement exacte et honnête pour les éléments sans surcharge manuelle."""
    if statut == "jamais_teste":
        return {
            "formes": [
                {
                    "forme": f"{sym} (Atomes isolés en accélérateur)",
                    "etat": "Synthétique éphémère",
                    "impact_vivant": f"Aucun test biologique physiquement réalisable : demi-vie maximale {demi_vie}, quelques atomes produits au monde.",
                    "niveau": "inconnu"
                }
            ],
            "vivant": {
                "humain": f"Jamais testé sur aucun être vivant. {nom} (Z={z}) se désintègre ({demi_vie}) avant qu'on puisse en rassembler une quantité macroscopique ou le mettre au contact d'une cellule.",
                "microbes": "Jamais testé. Par analogie radiologique, tout atome isolé émettrait une particule alpha ou fissionnerait instantanément.",
                "plantes_animaux": "Jamais testé ni observé dans la nature terrestre."
            },
            "nature": {
                "eau_air": f"Réactivité chimique réelle largement inconnue (seules des expériences sur quelques atomes en phase gazeuse ou calcul relativiste existent pour Z={z}).",
                "geologie": "Absent de la croûte terrestre. Produit uniquement par fusion d'ions lourds dans des accélérateurs (Dubna, GSI, RIKEN, Berkeley).",
                "cycle": "Aucun cycle naturel sur Terre."
            }
        }

    if fam == "gaz_noble":
        return {
            "formes": [
                {"forme": f"{sym} (Gaz monoatomique)", "etat": "Gaz", "impact_vivant": "Chimiquement inerte ; asphyxiant uniquement s'il déplace l'oxygène de l'air.", "niveau": "neutre"}
            ],
            "vivant": {
                "humain": f"Non essentiel et chimiquement inerte. Comme l'azote ou le xénon, {nom} exerce un effet narcotique sous haute pression.",
                "microbes": "Aucune enzyme ne transforme ce gaz noble.",
                "plantes_animaux": "Diffuse passivement sans métabolisation."
            },
            "nature": {
                "eau_air": "Présent en traces dans l'atmosphère, très peu réactif avec l'eau et l'oxygène.",
                "geologie": "Issu du dégazage mantellique ou de désintégrations radioactives (ex. ⁴⁰K → ⁴⁰Ar).",
                "cycle": "Inerte dans l'atmosphère."
            }
        }

    if fam == "lanthanide":
        return {
            "formes": [
                {"forme": f"{sym}³⁺ (Ions / Sels de terre rare)", "etat": "Ion", "impact_vivant": "Rayon ionique proche de Ca²⁺ : interfère avec la coagulation et les canaux calciques à forte dose ; faiblement absorbé par voie orale.", "niveau": "toxique" if radio else "neutre"},
                {"forme": f"{sym}₂O₃ (Oxyde réfractaire)", "etat": "Solide", "impact_vivant": "Peu soluble ; poussières irritantes pour les poumons.", "niveau": "neutre"}
            ],
            "vivant": {
                "humain": f"Non essentiel chez l'humain. Faible toxicité orale, toxicité modérée en injection (imite Ca²⁺)." + (f" Radioactif ({demi_vie})." if radio else ""),
                "microbes": "Les lanthanides légers servent de cofacteurs à certaines bactéries méthanotrophes (protéine lanmoduline).",
                "plantes_animaux": "Peu absorbé ; utilisé comme traceur géochimique des sols."
            },
            "nature": {
                "eau_air": "Métal réactif s'oxydant à l'air et réagissant lentement avec l'eau froide (plus vite à chaud).",
                "geologie": "Présent dans les minerais de terres rares (monazite, bastnäsite).",
                "cycle": "Très cohérent avec les autres lanthanides lors de l'altération des roches."
            }
        }

    if fam == "actinide" or radio:
        return {
            "formes": [
                {"forme": f"{sym} (Isotopes radioactifs — {demi_vie})", "etat": "Solide / Ion", "impact_vivant": f"Radiotoxique (émissions alpha/bêta/gamma) : s'accumule dans les os, le foie ou les poumons en cas d'inhalation/ingestion.", "niveau": "radiotoxique"},
                {"forme": f"{sym}O₂ (Oxyde)", "etat": "Solide", "impact_vivant": "Particules insolubles très dangereuses si inhalées.", "niveau": "radiotoxique"}
            ],
            "vivant": {
                "humain": f"Aucun rôle biologique. Danger dominé par la radiotoxicité interne ({demi_vie}) ; étudié en radiobiologie et médecine nucléaire (ex. alpha-thérapie ciblée pour Ac/Ra).",
                "microbes": "Certains microbes radiorésistants et chélateurs (sidérophores) lient les actinides en solution.",
                "plantes_animaux": "Faible transfert racinaire mais fort impact radiologique sur les organismes exposés."
            },
            "nature": {
                "eau_air": "S'oxyde à l'air ; chimie complexe à plusieurs degrés d'oxydation en solution.",
                "geologie": "Naturel en traces (Th, Pa, Ra, Ac) ou synthétisé en réacteur nucléaire (Np, Am, Cm, Bk, Cf, Es).",
                "cycle": "Décroissance radioactive vers le plomb ou le bismuth stables."
            }
        }

    if fam == "alcalin":
        return {
            "formes": [
                {"forme": f"{sym}⁺ (Ion alcalin)", "etat": "Ion", "impact_vivant": "Imite K⁺ dans les cellules ; faible toxicité chimique à dose modérée.", "niveau": "neutre"},
                {"forme": f"{sym}⁰ (Métal pur)", "etat": "Solide", "impact_vivant": "Réaction explosive avec l'eau et l'humidité de l'air (base caustique + H₂).", "niveau": "mortel"}
            ],
            "vivant": {
                "humain": f"Non essentiel. {nom} (ion {sym}⁺) suit les voies du potassium dans les tissus (attention à l'isotope radioactif ¹³⁷Cs en cas d'accident nucléaire).",
                "microbes": "Transporté passivement par les pompes à potassium.",
                "plantes_animaux": "Absorbé par les plantes en compétition avec le potassium."
            },
            "nature": {
                "eau_air": "Explose violemment au contact de l'eau en libérant de l'hydrogène.",
                "geologie": "Traces dans les feldspaths, lépidolite et pollucite.",
                "cycle": "Très soluble sous forme ionique, piégé par les argiles."
            }
        }

    if fam == "alcalino_terreux":
        return {
            "formes": [
                {"forme": f"{sym}²⁺ (Sels solubles)", "etat": "Ion", "impact_vivant": "Imite Ca²⁺ dans les os et les muscles." + (" Sels solubles de baryum très toxiques (paralysie musculaire)." if sym == "Ba" else ""), "niveau": "toxique" if statut == "toxique" else "neutre"},
                {"forme": f"{sym}SO₄ / {sym}CO₃ (Sels insolubles)", "etat": "Solide", "impact_vivant": "BaSO₄ insoluble est avalé sans danger comme contraste en radiographie digestive." if sym == "Ba" else "Peu biodisponible, s'incorpore aux squelettes marins.", "niveau": "medical" if sym == "Ba" else "neutre"}
            ],
            "vivant": {
                "humain": f"Imite le calcium osseux. " + ("BaSO₄ insoluble sert en radio, mais BaCl₂ soluble est un poison mortel !" if sym == "Ba" else "Le strontium stable est peu toxique (ranélate de Sr en ostéoporose), mais ⁹⁰Sr radioactif se fixe dans les os."),
                "microbes": "Certains protozoaires marins (acanthaires) bâtissent leur squelette en sulfate de strontium (SrSO₄) !",
                "plantes_animaux": "S'incorpore dans les coquilles et squelettes calcaires."
            },
            "nature": {
                "eau_air": "Métal réactif s'oxydant rapidement à l'air et réagissant avec l'eau.",
                "geologie": "Célestine (SrSO₄), barytine (BaSO₄).",
                "cycle": "Suit étroitement le cycle géochimique du calcium."
            }
        }

    # Métaux de transition, métaux pauvres, métalloïdes
    est_oligo = statut in ("oligo", "benefique")
    est_tox = statut == "toxique"
    niv = "vital" if est_oligo else ("toxique" if est_tox else "neutre")
    return {
        "formes": [
            {"forme": f"{sym}⁰ (Métal / Corps pur)", "etat": etat.capitalize(), "impact_vivant": f"Forme élémentaire {'toxique en poussières/vapeurs' if est_tox else 'peu réactive à température ambiante'}.", "niveau": "toxique" if est_tox else "neutre"},
            {"forme": f"Ions & Oxydes de {nom}", "etat": "Ion / Oxyde", "impact_vivant": (
                f"Cofacteur enzymatique essentiel ou bénéfique à l'état de traces (toxique en excès)." if est_oligo
                else f"Toxique par liaison aux protéines ou stress oxydatif (ex. OsO₄ fixe les tissus et détruit la cornée)." if est_tox
                else f"Non essentiel chez l'humain ; toxicité généralement faible à modérée selon la solubilité."
            ), "niveau": niv}
        ],
        "vivant": {
            "humain": (
                f"Oligo-élément ou élément bénéfique ({nom}, Z={z}) impliqué dans des enzymes clés (ex. vitamine B12 pour Co, nitrogénase/xanthine oxydase pour Mo, superoxyde dismutase pour Mn, parois/os pour B)."
                if est_oligo else
                f"Non essentiel et potentiellement toxique ({nom}, Z={z}) : provoque irritation, atteintes organiques ou toxicité cellulaire selon la forme chimique."
                if est_tox else
                f"Non essentiel au métabolisme humain. Testé en toxicologie et biomatériaux (ex. Ta très biocompatible, Ga en imagerie/antibactérien, Bi en pansement gastrique)."
            ),
            "microbes": (
                f"Utilisé par des métalloenzymes microbiennes spécialisées (hydrogénases à Ni, nitrogénases à Mo/V, enzymes à Mn/Co)."
                if est_oligo else
                f"De nombreux microbes disposent de pompes d'efflux ou de précipitation pour tolérer {nom}."
            ),
            "plantes_animaux": (
                f"Important pour certains organismes (ex. vanadium chez les ascidies, bore indispensable aux parois végétales, nickel dans l'uréase des plantes)."
                if est_oligo else
                f"Peu absorbé ou exclu par les racines ; bioaccumulation variable selon le pH du sol."
            )
        },
        "nature": {
            "eau_air": f"État {etat} à 20 °C ; réactivité modérée avec O₂ et H₂O (souvent protégé par un oxyde de surface).",
            "geologie": f"Présent dans la croûte terrestre (~{ELEMENTS_BASE[z-1][11]} ppm) sous forme d'oxydes, sulfures ou silicates.",
            "cycle": "Érosion géologique, dépôts hydrothermaux et dispersion industrielle moderne."
        }
    }

# Catalogue de 45+ réactions chimiques emblématiques élément <-> élément
REACTIONS = [
    {"id": "na-cl", "a": "Na", "b": "Cl", "equation": "2 Na + Cl₂ → 2 NaCl", "produit": "Chlorure de sodium (sel de table)", "type": "vivant", "violence": "extreme", "conditions": "Température ambiante / étincelle", "effet_vivant": "Deux éléments mortels (métal explosif + gaz de combat) fusionnent en sel vital indispensable aux nerfs !", "effet_nature": "Constituant majeur de la salinité des océans (35 g/L).", "source": "IUPAC / Biochimie"},
    {"id": "h-o", "a": "H", "b": "O", "equation": "2 H₂ + O₂ → 2 H₂O", "produit": "Eau liquide / vapeur", "type": "vivant", "violence": "extreme", "conditions": "Étincelle ou catalyseur Pt", "effet_vivant": "Explosion violente en gaz, mais produit la molécule berceau de toute la vie sur Terre.", "effet_nature": "Forme les océans, les nuages et le cycle hydrologique.", "source": "Thermochimie NIST"},
    {"id": "c-o", "a": "C", "b": "O", "equation": "C + O₂ → CO₂ (ou 2 C + O₂ → 2 CO)", "produit": "Dioxyde / Monoxyde de carbone", "type": "nature", "violence": "vive", "conditions": "Combustion (>400 °C) ou respiration cellulaire", "effet_vivant": "CO₂ nourrit les plantes et tamponne le sang ; manque d'O₂ produit CO mortel.", "effet_nature": "Moteur du cycle du carbone et de l'effet de serre.", "source": "GIEC / NIST"},
    {"id": "c-n", "a": "C", "b": "N", "equation": "C + N (en acide) → HCN / CN⁻", "produit": "Acide cyanhydrique / Cyanure", "type": "toxique", "violence": "vive", "conditions": "Haute température / chimie prébiotique ou industrielle", "effet_vivant": "Bloque instantanément la respiration mitochondriale (poison foudroyant), pourtant précurseur probable des bases de l'ADN prébiotique !", "effet_nature": "Présent en traces dans les noyaux d'amandes amères et dans les comètes.", "source": "ATSDR / Chimie prébiotique"},
    {"id": "fe-o", "a": "Fe", "b": "O", "equation": "4 Fe + 3 O₂ → 2 Fe₂O₃", "produit": "Oxyde de fer (rouille / hématite)", "type": "nature", "violence": "douce", "conditions": "Air humide ou haute température", "effet_vivant": "Dans l'hémoglobine, Fe²⁺ lie O₂ réversiblement SANS rouiller grâce à la poche protéique de l'hème.", "effet_nature": "A précipité les gisements de fer rubané lors de la Grande Oxydation (−2,4 Ga) et colore Mars en rouge.", "source": "Géochimie / Biochimie"},
    {"id": "fe-s", "a": "Fe", "b": "S", "equation": "Fe + S → FeS / FeS₂", "produit": "Sulfure de fer / Pyrite", "type": "vivant", "violence": "vive", "conditions": "Chauffage ou sources hydrothermales", "effet_vivant": "Les clusters [Fe–S] forment le cœur catalytique des plus anciennes enzymes du vivant (théorie du monde fer-soufre).", "effet_nature": "Minéral abondant des fumeurs noirs abyssaux.", "source": "Wächtershäuser / Origine vie"},
    {"id": "ca-p", "a": "Ca", "b": "P", "equation": "10 Ca²⁺ + 6 PO₄³⁻ + 2 OH⁻ → Ca₁₀(PO₄)₆(OH)₂", "produit": "Hydroxyapatite (os & dents)", "type": "vivant", "violence": "douce", "conditions": "Milieu physiologique pH 7,4", "effet_vivant": "Bâtit le squelette et l'émail dentaire de tous les vertébrés.", "effet_nature": "Se fossilise en roches phosphatées durables.", "source": "Biominéralisation"},
    {"id": "mg-n", "a": "Mg", "b": "N", "equation": "Mg²⁺ + Porphyrine(N₄) → Chlorophylle", "produit": "Complexe Mg-chlorophylle (et Mg₃N₂ à chaud)", "type": "vivant", "violence": "douce", "conditions": "Enzymatique (chélatase) / 700 °C en gaz", "effet_vivant": "Capte les photons solaires pour alimenter toute la biosphère terrestre.", "effet_nature": "Verdit les continents et oxygène l'atmosphère.", "source": "Biologie végétale"},
    {"id": "hg-c", "a": "Hg", "b": "C", "equation": "Hg²⁺ + CH₃⁻ (bactéries) → CH₃Hg⁺", "produit": "Méthylmercure", "type": "toxique", "violence": "douce", "conditions": "Sédiments anoxiques + bactéries sulfato-réductrices", "effet_vivant": "Transforme le mercure inorganique en neurotoxique liposoluble qui traverse le placenta et le cerveau.", "effet_nature": "Se bioamplifie tout au long des chaînes alimentaires marines.", "source": "OMS / Minamata"},
    {"id": "pt-cl", "a": "Pt", "b": "Cl", "equation": "Pt + Cl⁻ + NH₃ → cis-[Pt(NH₃)₂Cl₂]", "produit": "Cisplatine (anticancéreux)", "type": "medical", "violence": "douce", "conditions": "Synthèse de coordination", "effet_vivant": "Dans la cellule, les Cl⁻ partent et le Pt se soude à l'ADN tumoral pour déclencher l'apoptose.", "effet_nature": "Métal noble inerte seul, actif uniquement en complexe.", "source": "Oncologie / Rosenberg 1965"},
    {"id": "k-o", "a": "K", "b": "O", "equation": "K + O₂ → KO₂", "produit": "Superoxyde de potassium", "type": "explosif", "violence": "extreme", "conditions": "Air ambiant", "effet_vivant": "Absorbe le CO₂ expiré et régénère l'O₂ respirable dans les sous-marins et capsules spatiales !", "effet_nature": "Impossible de trouver du potassium métallique libre dans la nature.", "source": "Chimie inorganique"},
    {"id": "h-n", "a": "H", "b": "N", "equation": "N₂ + 3 H₂ ⇌ 2 NH₃", "produit": "Ammoniac (Haber-Bosch / Nitrogénase)", "type": "vivant", "violence": "vive", "conditions": "450 °C + 200 bar (usine) OU 20 °C (bactéries !)", "effet_vivant": "Nourrit la moitié de l'humanité via les engrais ; réalisé à température ambiante par les bactéries grâce au cofacteur Fe-Mo.", "effet_nature": "Base du cycle biologique de l'azote.", "source": "Prix Nobel Haber / Bosch"},
    {"id": "h-cl", "a": "H", "b": "Cl", "equation": "H₂ + Cl₂ → 2 HCl", "produit": "Acide chlorhydrique", "type": "vivant", "violence": "extreme", "conditions": "Lumière UV (explosion photochimique)", "effet_vivant": "Produit par notre estomac (pH ~1,5) pour digérer les protéines et tuer les microbes ingérés.", "effet_nature": "Émis par les volcans ; très soluble dans l'eau.", "source": "Physiologie / NIST"},
    {"id": "h-s", "a": "H", "b": "S", "equation": "H₂ + S → H₂S", "produit": "Sulfure d'hydrogène", "type": "toxique", "violence": "douce", "conditions": "Volcans, décomposition anaérobie", "effet_vivant": "Tue comme le cyanure à >500 ppm, mais sert de messager vasculaire à doses nanomolaires et de nourriture aux écosystèmes abyssaux.", "effet_nature": "Émis par les marais, volcans et sources hydrothermales.", "source": "ATSDR / Abyssologie"},
    {"id": "s-o", "a": "S", "b": "O", "equation": "S + O₂ → SO₂ (→ H₂SO₄)", "produit": "Dioxyde de soufre / Acide sulfurique", "type": "nature", "violence": "vive", "conditions": "Combustion ou éruption volcanique", "effet_vivant": "Irritant pulmonaire ; pluies acides détruisant forêts et lacs.", "effet_nature": "Aérosols stratosphériques refroidissant la planète après de grandes éruptions (Pinatubo 1991).", "source": "Volcanologie"},
    {"id": "si-o", "a": "Si", "b": "O", "equation": "Si + O₂ → SiO₂", "produit": "Silice / Quartz", "type": "nature", "violence": "douce", "conditions": "Oxydation naturelle", "effet_vivant": "Coques de verre des diatomées marines ; poussière de quartz cristallin provoque la silicose.", "effet_nature": "Constituant principal du sable, des granites et de la croûte continentale.", "source": "Minéralogie"},
    {"id": "al-o", "a": "Al", "b": "O", "equation": "4 Al + 3 O₂ → 2 Al₂O₃", "produit": "Alumine / Corindon", "type": "nature", "violence": "vive", "conditions": "Air ambiant (passivation) ou poudre (thermite)", "effet_vivant": "La couche nanométrique d'Al₂O₃ rend les ustensiles en aluminium inertes à pH neutre.", "effet_nature": "Forme les saphirs et rubis (avec traces de Cr/Ti).", "source": "Chimie des matériaux"},
    {"id": "al-fe", "a": "Al", "b": "Fe", "equation": "2 Al + Fe₂O₃ → Al₂O₃ + 2 Fe", "produit": "Réaction aluminothermique (Thermite)", "type": "explosif", "violence": "extreme", "conditions": "Allumage >1 200 °C", "effet_vivant": "Atteint >2 500 °C en quelques secondes (soudure de rails) ; projection de fer liquide.", "effet_nature": "Illustre la plus grande affinité de l'aluminium pour l'oxygène que celle du fer.", "source": "Thermochimie"},
    {"id": "mg-o", "a": "Mg", "b": "O", "equation": "2 Mg + O₂ → 2 MgO", "produit": "Oxyde de magnésium (Magnésie)", "type": "explosif", "violence": "extreme", "conditions": "Flamme d'allumage", "effet_vivant": "Flamme UV aveuglante ; la magnésie finale est utilisée comme antiacide et en escalade.", "effet_nature": "Périclase dans le manteau terrestre.", "source": "Chimie inorganique"},
    {"id": "ca-c", "a": "Ca", "b": "C", "equation": "Ca²⁺ + CO₃²⁻ → CaCO₃", "produit": "Carbonate de calcium (Calcaire / Corail)", "type": "nature", "violence": "douce", "conditions": "Océans / Biominéralisation", "effet_vivant": "Construit les récifs coralliens, les coquilles et les coquilles d'œufs.", "effet_nature": "Principal puits géologique de CO₂ de la Terre.", "source": "Océanographie"},
    {"id": "ca-f", "a": "Ca", "b": "F", "equation": "Ca²⁺ + 2 F⁻ → CaF₂", "produit": "Fluorine / Fluoroapatite", "type": "medical", "violence": "douce", "conditions": "Émail dentaire ou intoxication HF", "effet_vivant": "Renforce les dents à faible dose ; en brûlure par HF, cette réaction vide le sang de son calcium et arrête le cœur !", "effet_nature": "Minéral fluorescent naturel (fluorine).", "source": "Toxicologie médicale"},
    {"id": "h-f", "a": "H", "b": "F", "equation": "H₂ + F₂ → 2 HF", "produit": "Acide fluorhydrique", "type": "explosif", "violence": "extreme", "conditions": "Explose même dans le noir et à −250 °C !", "effet_vivant": "Un des liquides les plus traîtres en laboratoire : dissout le verre et pénètre jusqu'aux os en chélatant le calcium.", "effet_nature": "Émis en traces par certains volcans (Islande).", "source": "Sécurité chimique"},
    {"id": "p-o", "a": "P", "b": "O", "equation": "P₄ + 5 O₂ → P₄O₁₀ (→ PO₄³⁻)", "produit": "Pentoxyde de phosphore / Phosphates", "type": "explosif", "violence": "extreme", "conditions": "Auto-inflammation à 30 °C à l'air (P blanc)", "effet_vivant": "Brûlures atroces en phosphore blanc, mais son produit hydraté (phosphate) forme l'ADN et l'ATP !", "effet_nature": "Nourrit toute la biosphère sous forme de phosphates.", "source": "Chimie / Biologie"},
    {"id": "c-h", "a": "C", "b": "H", "equation": "C + 2 H₂ → CH₄ (Hydrocarbures)", "produit": "Méthane & Hydrocarbures", "type": "nature", "violence": "douce", "conditions": "Archées méthanogènes ou diagenèse", "effet_vivant": "Produit par les bactéries/archées de notre intestin et des ruminants ; gaz inflammable.", "effet_nature": "Puissant gaz à effet de serre ; lacs liquides sur Titan.", "source": "Biogéochimie"},
    {"id": "n-o", "a": "N", "b": "O", "equation": "N₂ + O₂ → 2 NO (→ NO₂)", "produit": "Oxydes d'azote (NO, NO₂)", "type": "vivant", "violence": "vive", "conditions": "Foudre, moteurs ou enzyme NO-synthase", "effet_vivant": "NO dilate nos artères (Prix Nobel 1998) ; NO₂ irrite les bronches (pollution urbaine).", "effet_nature": "La foudre fabrique des millions de tonnes d'engrais azotés naturels par an.", "source": "Physiologie / Atmosphère"},
    {"id": "cu-o", "a": "Cu", "b": "O", "equation": "2 Cu + O₂ + CO₂ + H₂O → Cu₂(OH)₂CO₃", "produit": "Patine vert-de-gris / Malachite", "type": "nature", "violence": "douce", "conditions": "Air humide (lent)", "effet_vivant": "Les ions Cu²⁺ libérés détruisent bactéries et champignons.", "effet_nature": "Protège les toits et la Statue de la Liberté de la corrosion profonde.", "source": "Chimie des surfaces"},
    {"id": "cu-s", "a": "Cu", "b": "S", "equation": "Cu + S → CuS / Cu₂S", "produit": "Covellite / Chalcocite", "type": "nature", "violence": "vive", "conditions": "Chauffage ou fluides hydrothermaux", "effet_vivant": "La métallothionéine cellulaire utilise des soufres pour piéger le cuivre en excès.", "effet_nature": "Gisements majeurs de cuivre sur Terre.", "source": "Géologie"},
    {"id": "ag-s", "a": "Ag", "b": "S", "equation": "4 Ag + 2 H₂S + O₂ → 2 Ag₂S + 2 H₂O", "produit": "Sulfure d'argent (ternissement noir)", "type": "nature", "violence": "douce", "conditions": "Air ambiant contenant traces de H₂S", "effet_vivant": "L'argent piège les thiols (-SH) des bactéries, ce qui les tue.", "effet_nature": "Explique pourquoi l'argenterie noircit près des œufs ou du soufre.", "source": "Chimie"},
    {"id": "hg-s", "a": "Hg", "b": "S", "equation": "Hg + S → HgS", "produit": "Cinabre (Sulfure de mercure)", "type": "toxique", "violence": "douce", "conditions": "Contact direct (utilisé pour neutraliser un thermomètre cassé)", "effet_vivant": "Fixe le mercure liquide volatile en solide très insoluble ; dans le corps, Hg se fixe aux protéines soufrées.", "effet_nature": "Minerai principal de mercure dans la croûte.", "source": "Toxicologie / Géologie"},
    {"id": "hg-se", "a": "Hg", "b": "Se", "equation": "Hg²⁺ + Se²⁻ → HgSe (Tiemannite)", "produit": "Séléniure de mercure (Antidote naturel !)", "type": "vivant", "violence": "douce", "conditions": "Foie des mammifères marins & humains", "effet_vivant": "Le sélénium piège le mercure en cristaux inertes HgSe — protégeant dauphins et thons, mais épuisant les réserves de sélénium !", "effet_nature": "Mécanisme de détoxification naturel des prédateurs marins.", "source": "Ralston & Raymond, Toxicology"},
    {"id": "as-s", "a": "As", "b": "S", "equation": "As(III) + 2 R–SH → As(SR)₂", "produit": "Inhibition des enzymes à soufre / Orpiment", "type": "toxique", "violence": "douce", "conditions": "Milieu cellulaire", "effet_vivant": "Mécanisme principal du poison arsenic : verrouille les groupes dithiol de l'acide lipoïque et stoppe l'énergie cellulaire.", "effet_nature": "Forme les minéraux jaune/rouge orpiment et réalgar.", "source": "Biochimie toxicologique"},
    {"id": "pb-s", "a": "Pb", "b": "S", "equation": "Pb + S → PbS", "produit": "Galène (Sulfure de plomb)", "type": "nature", "violence": "douce", "conditions": "Hydrothermalisme / Chimie", "effet_vivant": "Comme Hg et As, Pb²⁺ se lie aux groupes -SH des enzymes (bloque la synthèse de l'hémoglobine).", "effet_nature": "Minerai cubique métallique majeur du plomb.", "source": "Minéralogie"},
    {"id": "zn-cl", "a": "Zn", "b": "Cl", "equation": "Zn + 2 HCl → ZnCl₂ + H₂", "produit": "Chlorure de zinc + Hydrogène", "type": "industrie", "violence": "vive", "conditions": "Température ambiante en acide", "effet_vivant": "Réaction classique de laboratoire ; les fumées de ZnCl₂ sont très toxiques pour les poumons.", "effet_nature": "Dissolution rapide du zinc en milieu acide.", "source": "Chimie générale"},
    {"id": "li-o", "a": "Li", "b": "O", "equation": "4 Li + O₂ → 2 Li₂O (et LiOH + CO₂)", "produit": "Oxyde / Hydroxyde de lithium", "type": "industrie", "violence": "vive", "conditions": "Air / Capsules spatiales", "effet_vivant": "LiOH a sauvé l'équipage d'Apollo 13 en absorbant le CO₂ mortel de la cabine !", "effet_nature": "Le lithium métallique s'oxyde en quelques secondes à l'air.", "source": "NASA Apollo 13"},
    {"id": "cs-f", "a": "Cs", "b": "F", "equation": "2 Cs + F₂ → 2 CsF", "produit": "Fluorure de césium", "type": "explosif", "violence": "extreme", "conditions": "Contact spontané (écart d'électronégativité maximal : 3,19 !)", "effet_vivant": "L'union des deux extrêmes chimiques du tableau périodique : explosion violente immédiate.", "effet_nature": "Pure liaison ionique de référence.", "source": "Pauling / Chimie"},
    {"id": "xe-f", "a": "Xe", "b": "F", "equation": "Xe + 2 F₂ → XeF₄", "produit": "Tétrafluorure de xénon", "type": "industrie", "violence": "vive", "conditions": "400 °C / 6 atm", "effet_vivant": "En 1962, Neil Bartlett a prouvé que les « gaz inertes » ne sont pas totalement inertes ! Hydrolysé par l'eau en HF toxique.", "effet_nature": "Réaction impossible naturellement sur Terre.", "source": "Bartlett 1962"},
    {"id": "u-o", "a": "U", "b": "O", "equation": "U + O₂ → UO₂ / U₃O₈", "produit": "Dioxyde d'uranium (Uraninite)", "type": "nature", "violence": "vive", "conditions": "Air (poudre pyrophorique) ou eau oxygénée", "effet_vivant": "Les bactéries réduisent UO₂²⁺ soluble en UO₂ solide pour immobiliser la pollution nucléaire.", "effet_nature": "Combustible des réacteurs et minerai naturel.", "source": "Géomicrobiologie"},
    {"id": "i-k", "a": "I", "b": "K", "equation": "2 K + I₂ → 2 KI", "produit": "Iodure de potassium (Comprimés anti-radiations)", "type": "medical", "violence": "vive", "conditions": "Synthèse chimique", "effet_vivant": "Sature la thyroïde en iode stable pour bloquer l'absorption de l'iode-131 radioactif après un accident nucléaire.", "effet_nature": "Ajouté au sel de table contre les carences mondiales.", "source": "OMS / IRSN"},
    {"id": "au-cl", "a": "Au", "b": "Cl", "equation": "Au + Eau régale (HCl + HNO₃) → HAuCl₄", "produit": "Acide chloraurique", "type": "industrie", "violence": "vive", "conditions": "Acide nitrique + chlorhydrique concentrés", "effet_vivant": "Seule voie acide dissolvant l'or pur ; précurseur des nanoparticules d'or médicales (tests antigéniques).", "effet_nature": "Les bactéries Cupriavidus réduisent AuCl₄⁻ en pépites d'or pur.", "source": "Chimie analytique"},
    {"id": "ti-o", "a": "Ti", "b": "O", "equation": "Ti + O₂ → TiO₂", "produit": "Dioxyde de titane", "type": "medical", "violence": "douce", "conditions": "Instantané en surface à l'air", "effet_vivant": "Rend les prothèses en titane parfaitement acceptées par l'os humain ; en nanoparticule UV, détruit les bactéries.", "effet_nature": "Rutile naturel ; pigment blanc le plus utilisé au monde.", "source": "Biomatériaux"},
    {"id": "cr-o", "a": "Cr", "b": "O", "equation": "Cr³⁺ + oxydant MnO₂ → CrO₄²⁻ (Cr VI)", "produit": "Chromate toxique vs Oxyde Cr₂O₃", "type": "toxique", "violence": "douce", "conditions": "Oxydation dans les sols ou l'industrie", "effet_vivant": "Fait basculer le chrome d'un état peu dangereux (Cr III) à un cancérigène redoutable (Cr VI).", "effet_nature": "Réversible par les bactéries réductrices de chromates.", "source": "ATSDR"},
    {"id": "co-c", "a": "Co", "b": "C", "equation": "Co³⁺ + Corrine → Vitamine B12 (Cobalamine)", "produit": "Vitamine B12 (seule liaison Co–C naturelle !)", "type": "vivant", "violence": "douce", "conditions": "Biosynthèse exclusive par bactéries & archées", "effet_vivant": "Unique vitamine contenant une liaison métal-carbone ; indispensable aux globules rouges et à la myéline des nerfs.", "effet_nature": "Fabriquée uniquement par des microbes, jamais par les plantes ni les animaux.", "source": "Biochimie / Hodgkin (Nobel 1964)"},
    {"id": "mo-n", "a": "Mo", "b": "N", "equation": "Cofacteur FeMo + N₂ → 2 NH₃", "produit": "Fixation biologique de l'azote", "type": "vivant", "violence": "douce", "conditions": "Température ambiante dans les nodules racinaires", "effet_vivant": "Sans le molybdène au cœur de la nitrogénase, l'azote de l'air resterait inaccessible à la vie.", "effet_nature": "Alimente en protéines les légumineuses et les océans.", "source": "Microbiologie"},
    {"id": "br-s", "a": "Br", "b": "S", "equation": "Br⁻ + H₂O₂ (Péroxydasine) → Liaison S=N collagène IV", "produit": "Réticulation du collagène IV tissulaire", "type": "vivant", "violence": "douce", "conditions": "Enzymatique dans tous les tissus animaux", "effet_vivant": "Découvert en 2014 : le brome est indispensable pour souder l'architecture de base de tous les tissus animaux !", "effet_nature": "Cycle marin du brome.", "source": "McCall et al., Cell 2014"},
    {"id": "gd-n", "a": "Gd", "b": "N", "equation": "Gd³⁺ + Chélateur azoté (DOTA) → [Gd(DOTA)]⁻", "produit": "Agent de contraste IRM sûr", "type": "medical", "violence": "douce", "conditions": "Complexation macrocyclique", "effet_vivant": "Neutralise la toxicité calcique du Gd³⁺ libre tout en gardant ses 7 électrons célibataires visibles en IRM.", "effet_nature": "Très stable, passe intact dans les eaux usées hospitalières.", "source": "Radiologie / Chimie"},
]

def build(out_path: str = OUT_PATH):
    elements = []
    for row in ELEMENTS_BASE:
        z, sym, nom, fam, per, grp, masse, etat, en, radio, statut, ppm, demi_vie = row
        det = DETAILS.get(sym) or generer_fiche_defaut(z, sym, nom, fam, etat, en, radio, statut, demi_vie)
        elements.append({
            "z": z,
            "symbole": sym,
            "nom": nom,
            "famille": fam,
            "periode": per,
            "groupe": grp,
            "masse": masse,
            "etat_20c": etat,
            "electronegativite": en,
            "radioactif": radio,
            "statut_vivant": statut,
            "abondance_croute_ppm": ppm,
            "demi_vie": demi_vie,
            "formes": det["formes"],
            "vivant": det["vivant"],
            "nature": det["nature"],
        })

    counts = {}
    for e in elements:
        counts[e["statut_vivant"]] = counts.get(e["statut_vivant"], 0) + 1

    catalogue = {
        "titre": "Observatoire Éléments 3D — Matière, Vivant & Nature",
        "genere_le": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "nb_elements": len(elements),
        "nb_reactions": len(REACTIONS),
        "repartition_vivant": counts,
        "sources": [
            {"nom": "IUPAC Periodic Table of Elements (2024)", "url": "https://iupac.org/what-we-do/periodic-table-of-elements/"},
            {"nom": "Remick & Helmann (2023) — The Periodic Table of Life", "url": "https://doi.org/10.1016/bs.ampbs.2022.11.001"},
            {"nom": "McCall et al. (2014) — Bromine is an essential trace element (Cell)", "url": "https://doi.org/10.1016/j.cell.2014.05.009"},
            {"nom": "ATSDR / WHO — Toxicological Profiles", "url": "https://www.atsdr.cdc.gov/toxprofiledocs/index.html"},
            {"nom": "IAEA LiveChart of Nuclides", "url": "https://www-nds.iaea.org/relnsd/vcharthtml/VChartHTML.html"},
            {"nom": "NIST Chemistry WebBook", "url": "https://webbook.nist.gov/chemistry/"},
        ],
        "elements": elements,
        "reactions": REACTIONS,
    }

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(catalogue, f, ensure_ascii=False, indent=2)
    os.replace(tmp, out_path)

    print(f"Catalogue généré : {out_path} ({len(elements)} éléments, {len(REACTIONS)} réactions)")
    print("Répartition vivant :", counts)
    return catalogue


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Générateur déterministe du catalogue des 118 éléments IUPAC")
    parser.add_argument("--output", default=OUT_PATH, help="Chemin du fichier elements_catalogue.json")
    args = parser.parse_args(argv)
    build(out_path=args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
