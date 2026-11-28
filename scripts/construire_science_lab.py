#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SIG-NOMINOMI | Author: KAMDEM FOTSO Patrick (nominomi) | B64: bm9taW5vbWktcGF0cmljay1jcmVhdGlvbi1zb3V2ZXJhaW5lLTIwMjY= | SHA256: af6152e817c761ccf74e9430053b2bd172802a3df02fd8a9bc8a13a415d40433 | KeyFP: f652572dc278490f
"""assembleur statique autonome pour science.matourdecontrole.fr."""  # [NON SOURCÉ]
import os
import re
import shutil

SRC_MODS = "/home/orel/cockpit-generique/modules"  # [NON SOURCÉ]
SRC_ZAUNER = "/home/orel/oqp-zauner/solveur_zauner_sic.py"  # [NON SOURCÉ]
DEST = "/home/orel/open-science-3d-lab"  # [NON SOURCÉ]


def _nettoyer_html(txt, rel_vendor="../vendor/three.module.js"):  # [NON SOURCÉ]
    txt = txt.replace("/modules/constellation/vendor/three.module.js", rel_vendor)
    txt = txt.replace("/modules/observatoire-terre/assets/", "./assets/")  # [NON SOURCÉ]
    txt = txt.replace("/modules/observatoire-terre/terre_catalogue.json", "./terre_catalogue.json")  # [NON SOURCÉ]
    txt = txt.replace("/modules/observatoire-sparc/sparc_models.json", "./sparc_models.json")  # [NON SOURCÉ]
    txt = txt.replace("/modules/observatoire-elements/elements_catalogue.json", "./elements_catalogue.json")  # [NON SOURCÉ]
    txt = txt.replace("/modules/metro/index.html", "https://matourdecontrole.fr/")  # [NON SOURCÉ]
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

    idx = open(os.path.join(SRC_MODS, "observatoire-public/index.html"), encoding="utf-8").read()  # [NON SOURCÉ]
    idx = idx.replace('src="/modules/observatoire-terre/"', 'src="./terre/"')  # [NON SOURCÉ]
    idx = idx.replace(
        '<button type="button" class="dock-btn labo" id="btn-labo" aria-pressed="false">🔬 Mode Labo</button>',
        '<button type="button" class="dock-btn labo" id="btn-labo" aria-pressed="false">🔬 Mode Labo</button>\n      <a class="dock-btn" href="https://github.com/fotsopatrick/open-science-3d-lab" target="_blank" rel="noopener" style="text-decoration:none">GitHub</a>\n      <a class="dock-btn" href="https://matourdecontrole.fr/" style="text-decoration:none">CV</a>',  # [NON SOURCÉ]
    )
    with open(os.path.join(DEST, "index.html"), "w", encoding="utf-8") as f:
        f.write(idx)

    appjs = open(os.path.join(SRC_MODS, "observatoire-public/app.js"), encoding="utf-8").read()  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-terre/"', '"./terre/"')  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-soleil/"', '"./soleil/"')  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-sparc/"', '"./sparc/"')  # [NON SOURCÉ]
    appjs = appjs.replace('"/modules/observatoire-elements/"', '"./elements/"')  # [NON SOURCÉ]
    with open(os.path.join(DEST, "app.js"), "w", encoding="utf-8") as f:
        f.write(appjs)

    t_html = open(os.path.join(SRC_MODS, "observatoire-terre/index.html"), encoding="utf-8").read()  # [NON SOURCÉ]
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

    s_html = open(os.path.join(SRC_MODS, "observatoire-soleil/index.html"), encoding="utf-8").read()  # [NON SOURCÉ]
    with open(os.path.join(DEST, "soleil/index.html"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(_nettoyer_html(s_html))

    sp_html = open(os.path.join(SRC_MODS, "observatoire-sparc/index.html"), encoding="utf-8").read()  # [NON SOURCÉ]
    with open(os.path.join(DEST, "sparc/index.html"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(_nettoyer_html(sp_html))
    for fn in ("sparc_models.json", "statistiques_aic_bic.json", "hypotheses_h1_h7.json"):
        shutil.copy2(os.path.join(SRC_MODS, "observatoire-sparc", fn), os.path.join(DEST, "sparc", fn))

    el_html = open(os.path.join(SRC_MODS, "observatoire-elements/index.html"), encoding="utf-8").read()  # [NON SOURCÉ]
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
        "- **Earth 3D (1995-2026)**: USGS earthquakes, NOAA IBTrACS cyclones, NOAA SPC/NCEI tornadoes.\n"  # [NON SOURCÉ]
        "- **Sun 3D**: Protoplanetary disk formation and stellar encounters (Scholz, Gliese 710).\n"  # [NON SOURCÉ]
        "- **Galaxies & Cosmos 3D (SPARC)**: 175 galaxies, 3 391 Doppler points, AIC/BIC statistical residuals.\n"  # [NON SOURCÉ]
        "- **Elements 3D (IUPAC)**: 118 elements, chemical speciation, 45 reactions, A + B reactor.\n\n"  # [NON SOURCÉ]
        "Author: Patrick KAMDEM FOTSO — https://matourdecontrole.fr\n"  # [NON SOURCÉ]
    )
    with open(os.path.join(DEST, "README.md"), "w", encoding="utf-8") as f:  # [NON SOURCÉ]
        f.write(readme)

    print("ok", DEST)


if __name__ == "__main__":
    construire()
