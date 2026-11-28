#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SIG-NOMINOMI | Author: KAMDEM FOTSO Patrick (nominomi) | B64: bm9taW5vbWktcGF0cmljay1jcmVhdGlvbi1zb3V2ZXJhaW5lLTIwMjY= | SHA256: af6152e817c761ccf74e9430053b2bd172802a3df02fd8a9bc8a13a415d40433 | KeyFP: f652572dc278490f
"""assembleur statique autonome et pedagogique pour science.matourdecontrole.fr."""  # [NON SOURCÉ]
import os
import re
import shutil

SRC_MODS = "/home/orel/cockpit-generique/modules"  # [NON SOURCÉ]
SRC_ZAUNER = "/home/orel/oqp-zauner/solveur_zauner_sic.py"  # [NON SOURCÉ]
DEST = "/home/orel/open-science-3d-lab"  # [NON SOURCÉ]

METHODS_DRAWER_HTML = "\n".join([  # [NON SOURCÉ]
    '  <aside class="understand-drawer" id="methods-drawer" role="dialog" aria-label="Equations et pipelines Python">',  # [NON SOURCÉ]
    '    <div class="drawer-head"><div><div class="drawer-kicker">📐 Science Ouverte · Zéro Dogme</div><div class="drawer-title">Équations exactes &amp; Pipelines Python reproductibles</div></div><button type="button" class="icon-close" id="md-close" title="Fermer (Échap)">✕</button></div>',  # [NON SOURCÉ]
    '    <div class="story-block phys"><h3>🌌 SPARC (175 galaxies · 3 391 points Doppler)</h3><p>Accélération baryonique V_bar² = V_gas|V_gas| + Υ_d V_disk² + Υ_b V_bul² comparée à la relation radiale g_obs = g_bar / (1 − exp(−√(g_bar / a₀))) avec a₀ ≈ 1,2×10⁻¹⁰ m·s⁻². Sélection pénalisée sans paramètre caché : AIC = 2k + χ² et BIC = k·ln(N) + χ².</p><p style="margin-top:6px"><a href="./pipelines/calcul_sparc_zero_dogme.py" target="_blank" style="color:#38bdf8">→ calcul_sparc_zero_dogme.py</a> · <a href="./pipelines/calcul_aic_bic_residus.py" target="_blank" style="color:#38bdf8">calcul_aic_bic_residus.py</a></p></div>',  # [NON SOURCÉ]
    '    <div class="story-block see"><h3>🌍 Terre 3D (USGS + NOAA 1995–2026)</h3><p>32 ans d\'archives instrumentales brutes : catalogue sismique USGS ComCat (M ≥ 5.0, énergie rayonnée E ∝ 10^(1.5M)), trajectoires cycloniques NOAA IBTrACS et tornades NOAA SPC/NCEI.</p><p style="margin-top:6px"><a href="./pipelines/calcul_observatoire_terre.py" target="_blank" style="color:#38bdf8">→ calcul_observatoire_terre.py</a></p></div>',  # [NON SOURCÉ]
    '    <div class="story-block nums"><h3>⚛️ Éléments IUPAC (Z = 1..118) &amp; Spéciation</h3><p>Distinction stricte entre numéro atomique Z et forme chimique réelle face au vivant (Cl₂ toxique vs Cl⁻ vital, Pt⁰ inerte vs cisplatine antitumoral, méthylmercure vs séléniure HgSe) + 45 réactions.</p><p style="margin-top:6px"><a href="./pipelines/generer_catalogue_elements.py" target="_blank" style="color:#38bdf8">→ generer_catalogue_elements.py</a></p></div>',  # [NON SOURCÉ]
    '    <div class="story-block phys"><h3>🔬 Conjecture de Zauner (OQP #23 · SIC-POVM)</h3><p>Recherche numérique de fiduciels de Weyl-Heisenberg en dimension complexe d formant d² projecteurs équiangulaires vérifiant |⟨ψ_j|ψ_k⟩|² = 1/(d+1) pour tout j ≠ k.</p><p style="margin-top:6px"><a href="./pipelines/solveur_zauner_sic.py" target="_blank" style="color:#38bdf8">→ solveur_zauner_sic.py</a></p></div>',  # [NON SOURCÉ]
    "  </aside>",  # [NON SOURCÉ]
])


def _nettoyer_html(txt, rel_vendor="../vendor/three.module.js", is_sparc=False):  # [NON SOURCÉ]
    txt = txt.replace("/modules/constellation/vendor/three.module.js", rel_vendor)
    txt = txt.replace("/modules/observatoire-terre/assets/", "./assets/")  # [NON SOURCÉ]
    txt = txt.replace("/modules/observatoire-terre/terre_catalogue.json", "./terre_catalogue.json")  # [NON SOURCÉ]
    txt = txt.replace("/modules/observatoire-sparc/sparc_models.json", "./sparc_models.json")  # [NON SOURCÉ]
    txt = txt.replace("/modules/observatoire-elements/elements_catalogue.json", "./elements_catalogue.json")  # [NON SOURCÉ]
    txt = txt.replace("/modules/metro/index.html", "https://matourdecontrole.fr/")  # [NON SOURCÉ]
    txt = txt.replace(">← Métro</a>", ">← Portail</a>")  # [NON SOURCÉ]
    txt = re.sub(r'<option[^>]*value="link-labo-vitrine"[^>]*>.*?</option>\s*', "", txt)  # [NON SOURCÉ]
    txt = txt.replace('<option value="__metro">← Métro</option>', '<option value="__portail">← Portail</option>')  # [NON SOURCÉ]
    txt = txt.replace('"__metro"', '"__portail"')  # [NON SOURCÉ]
    txt = re.sub(r'<a[^>]*id="link-labo-vitrine"[^>]*>.*?</a>', "", txt, flags=re.S)  # [NON SOURCÉ]
    txt = txt.replace(
        'const endpoint = (window.location.port === "8799")\n    ? "/api/observatoire/agent"\n    : "http://127.0.0.1:8799/api/observatoire/agent";',  # [NON SOURCÉ]
        'const endpoint = "";',  # [NON SOURCÉ]
    )
    txt = txt.replace("http://127.0.0.1:8799/api/observatoire/agent", "")  # [NON SOURCÉ]
    txt = txt.replace(
        'if (agentStatusEl) agentStatusEl.textContent = "⏳ Interrogation de l\'agent Arthur (:8799/api/observatoire/agent)...";',  # [NON SOURCÉ]
        'if (agentStatusEl) agentStatusEl.textContent = "Mode autonome 3D actif (moteur scientifique local)";',  # [NON SOURCÉ]
    )
    txt = txt.replace(
        "  try {\n    const ctrl = new AbortController();",  # [NON SOURCÉ]
        "  if (!endpoint) { return; }\n  try {\n    const ctrl = new AbortController();",  # [NON SOURCÉ]
    )
    iframe_guard = "<script>if(window.self!==window.top){document.documentElement.classList.add('in-hub-iframe');}</script><style>html.in-hub-iframe #btnMetro{display:none!important;}</style>"  # [NON SOURCÉ]
    if is_sparc:
        sparc_fix = '<style id="sparc-hud-non-overlap">#btn-hud-float{right:auto!important;left:348px!important;bottom:12px!important;z-index:22;}@media(max-width:980px){#btn-hud-float{left:12px!important;}}</style>'  # [NON SOURCÉ]
        txt = txt.replace("</head>", sparc_fix + iframe_guard + "</head>", 1)  # [NON SOURCÉ]
    else:
        txt = txt.replace("</head>", iframe_guard + "</head>", 1)  # [NON SOURCÉ]
    return txt


def construire():
    os.makedirs(DEST, exist_ok=True)
    for sub in ("vendor", "terre", "terre/assets", "soleil", "sparc", "elements", "pipelines"):  # [NON SOURCÉ]
        os.makedirs(os.path.join(DEST, sub), exist_ok=True)

    with open(os.path.join(DEST, "CNAME"), "w", encoding="utf-8") as f:
        f.write("science.matourdecontrole.fr\n")  # [NON SOURCÉ]
    open(os.path.join(DEST, ".nojekyll"), "w", encoding="utf-8").close()  # [NON SOURCÉ]

    shutil.copy2(
        os.path.join(SRC_MODS, "constellation/vendor/three.module.js"),  # [NON SOURCÉ]
        os.path.join(DEST, "vendor/three.module.js"),  # [NON SOURCÉ]
    )

    with open(os.path.join(SRC_MODS, "observatoire-public/index.html"), encoding="utf-8") as f:  # [NON SOURCÉ]
        idx = f.read()  # [NON SOURCÉ]
    idx = idx.replace('src="/modules/observatoire-terre/"', 'src="./terre/"')  # [NON SOURCÉ]
    idx = idx.replace(
        "<title>Observatoire 3D — Terre, Soleil &amp; Galaxies</title>",  # [NON SOURCÉ]
        "<title>Open Science 3D Lab — Terre, Soleil, 175 Galaxies SPARC &amp; 118 Éléments</title>",  # [NON SOURCÉ]
    )
    idx = idx.replace(
        '<button type="button" class="dock-btn labo" id="btn-labo" aria-pressed="false">🔬 Mode Labo</button>',
        '<button type="button" class="dock-btn labo" id="btn-labo" aria-pressed="false">🔬 Mode Labo</button>\n      <button type="button" class="dock-btn" id="btn-methods" aria-expanded="false">📐 Méthode &amp; Scripts</button>\n      <a class="dock-btn" href="https://github.com/fotsopatrick/open-science-3d-lab" target="_blank" rel="noopener" style="text-decoration:none">GitHub</a>\n      <a class="dock-btn" href="https://matourdecontrole.fr/" style="text-decoration:none">← Portail</a>',  # [NON SOURCÉ]
    )
    idx = idx.replace("</aside>", "</aside>\n" + METHODS_DRAWER_HTML, 1)  # [NON SOURCÉ]
    with open(os.path.join(DEST, "index.html"), "w", encoding="utf-8") as f:
        f.write(idx)

    with open(os.path.join(SRC_MODS, "observatoire-public/app.js"), encoding="utf-8") as f:  # [NON SOURCÉ]
        appjs = f.read()  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-terre/"', '"./terre/"')  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-soleil/"', '"./soleil/"')  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-sparc/"', '"./sparc/"')  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-elements/"', '"./elements/"')  # [NON SOURCÉ]
    methods_js = "\n".join([  # [NON SOURCÉ]
        "",  # [NON SOURCÉ]
        'const btnMethods = document.getElementById("btn-methods");',  # [NON SOURCÉ]
        'const methodsDrawer = document.getElementById("methods-drawer");',  # [NON SOURCÉ]
        "function setMethods(open) {",  # [NON SOURCÉ]
        "  if (!methodsDrawer || !btnMethods) return;",  # [NON SOURCÉ]
        "  if (open) { setUnderstand(false); setGuide(false); }",  # [NON SOURCÉ]
        '  methodsDrawer.classList.toggle("open", open);',  # [NON SOURCÉ]
        '  backdrop.classList.toggle("open", open || state.understandOpen);',  # [NON SOURCÉ]
        '  btnMethods.classList.toggle("active", open);',  # [NON SOURCÉ]
        '  btnMethods.setAttribute("aria-expanded", String(open));',  # [NON SOURCÉ]
        "}",  # [NON SOURCÉ]
        'if (btnMethods) btnMethods.addEventListener("click", () => setMethods(!methodsDrawer.classList.contains("open")));',  # [NON SOURCÉ]
        'document.getElementById("md-close")?.addEventListener("click", () => setMethods(false));',  # [NON SOURCÉ]
        'backdrop.addEventListener("click", () => setMethods(false));',  # [NON SOURCÉ]
        'window.addEventListener("keydown", (e) => { if (e.key === "Escape") setMethods(false); });',  # [NON SOURCÉ]
    ]) + "\n"  # [NON SOURCÉ]
    with open(os.path.join(DEST, "app.js"), "w", encoding="utf-8") as f:
        f.write(appjs + methods_js)

    with open(os.path.join(SRC_MODS, "observatoire-terre/index.html"), encoding="utf-8") as f:  # [NON SOURCÉ]
        t_html = f.read()  # [NON SOURCÉ]
    with open(os.path.join(DEST, "terre/index.html"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(_nettoyer_html(t_html))
    shutil.copy2(
        os.path.join(SRC_MODS, "observatoire-terre/terre_catalogue.json"),  # [NON SOURCÉ]
        os.path.join(DEST, "terre/terre_catalogue.json"),  # [NON SOURCÉ]
    )
    for fn in os.listdir(os.path.join(SRC_MODS, "observatoire-terre/assets")):  # [NON SOURCÉ]
        shutil.copy2(
            os.path.join(SRC_MODS, "observatoire-terre/assets", fn),  # [NON SOURCÉ]
            os.path.join(DEST, "terre/assets", fn),  # [NON SOURCÉ]
        )

    with open(os.path.join(SRC_MODS, "observatoire-soleil/index.html"), encoding="utf-8") as f:  # [NON SOURCÉ]
        s_html = f.read()  # [NON SOURCÉ]
    with open(os.path.join(DEST, "soleil/index.html"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(_nettoyer_html(s_html))

    with open(os.path.join(SRC_MODS, "observatoire-sparc/index.html"), encoding="utf-8") as f:  # [NON SOURCÉ]
        sp_html = f.read()  # [NON SOURCÉ]
    with open(os.path.join(DEST, "sparc/index.html"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(_nettoyer_html(sp_html, is_sparc=True))
    for fn in ("sparc_models.json", "statistiques_aic_bic.json", "hypotheses_h1_h7.json"):
        shutil.copy2(os.path.join(SRC_MODS, "observatoire-sparc", fn), os.path.join(DEST, "sparc", fn))

    with open(os.path.join(SRC_MODS, "observatoire-elements/index.html"), encoding="utf-8") as f:  # [NON SOURCÉ]
        el_html = f.read()  # [NON SOURCÉ]
    with open(os.path.join(DEST, "elements/index.html"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(_nettoyer_html(el_html))
    shutil.copy2(
        os.path.join(SRC_MODS, "observatoire-elements/elements_catalogue.json"),  # [NON SOURCÉ]
        os.path.join(DEST, "elements/elements_catalogue.json"),  # [NON SOURCÉ]
    )

    pipelines = [
        (os.path.join(SRC_MODS, "observatoire-sparc/calcul_sparc_zero_dogme.py"), "calcul_sparc_zero_dogme.py"),  # [NON SOURCÉ]
        (os.path.join(SRC_MODS, "observatoire-sparc/calcul_aic_bic_residus.py"), "calcul_aic_bic_residus.py"),  # [NON SOURCÉ]
        (os.path.join(SRC_MODS, "observatoire-sparc/calcul_hypotheses_h1_h7.py"), "calcul_hypotheses_h1_h7.py"),  # [NON SOURCÉ]
        (os.path.join(SRC_MODS, "observatoire-terre/calcul_observatoire_terre.py"), "calcul_observatoire_terre.py"),  # [NON SOURCÉ]
        (os.path.join(SRC_MODS, "observatoire-elements/generer_catalogue_elements.py"), "generer_catalogue_elements.py"),  # [NON SOURCÉ]
        (SRC_ZAUNER, "solveur_zauner_sic.py"),
    ]
    for src, dst_name in pipelines:
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(DEST, "pipelines", dst_name))

    readme = (  # [NON SOURCÉ]
        "# Open Science 3D Lab\n\n"  # [NON SOURCÉ]
        "Live interactive 3D observatories: https://science.matourdecontrole.fr\n\n"  # [NON SOURCÉ]
        "Four zero-dogma scientific observatories built on public archives and reproducible Python pipelines:\n\n"  # [NON SOURCÉ]
        "- **Earth 3D (1995-2026)**: USGS ComCat earthquakes (`M >= 5.0`), NOAA IBTrACS cyclones, NOAA SPC/NCEI tornadoes.\n"  # [NON SOURCÉ]
        "- **Sun 3D**: Protoplanetary disk formation and stellar encounters (Scholz's star, Gliese 710).\n"  # [NON SOURCÉ]
        "- **Galaxies & Cosmos 3D (SPARC)**: 175 galaxies, 3,391 Doppler points, Newtonian baryons vs RAR `g_obs` and penalized `AIC / BIC` residuals.\n"  # [NON SOURCÉ]
        "- **Elements 3D (IUPAC)**: 118 elements, chemical speciation, 45 reactions, interactive `A + B` reactor, plus Zauner SIC-POVM solver (`|⟨ψ_j|ψ_k⟩|² = 1/(d+1)`).\n\n"  # [NON SOURCÉ]
        "Author: Patrick KAMDEM FOTSO — https://matourdecontrole.fr\n"  # [NON SOURCÉ]
    )
    with open(os.path.join(DEST, "README.md"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(readme)

    print("ok", DEST)


if __name__ == "__main__":
    construire()
