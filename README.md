# Open Science 3D Lab

Interactive 3D scientific observatories and reproducible pure-Python data pipelines (zero third-party Python dependencies, Python 3.10+ standard library only).

- **Live interactive site:** https://science.matourdecontrole.fr/
- **Author:** Patrick Kamdem Fotso — https://matourdecontrole.fr/
- **License:** [MIT License](./LICENSE) (code) · [Third-party attributions](./THIRD_PARTY_LICENSES.md) · [Scientific data sources & licenses](./SOURCES.md)

---

## Quickstart (Fresh Clone)

```bash
git clone https://github.com/nemesiorel/open-science-3d-lab.git
cd open-science-3d-lab

# 1. Run the full test suite in one command (offline, < 2s)
python3 run_tests.py
# or: make test

# 2. Reproduce the scientific pipelines from scratch
#    (downloads official SPARC archives if absent, rebuilds SPARC models,
#     AIC/BIC statistics, H1-H7 hypotheses, 118 IUPAC elements, verifies Earth
#     catalogue, and benchmarks the Zauner SIC-POVM solver)
python3 pipelines/run_all.py

# Optional: offline-only verification / deterministic regeneration
python3 pipelines/run_all.py --offline

# Optional: also re-download 32 years of USGS + NOAA Earth archives (~90 MB)
python3 pipelines/run_all.py --with-earth-download

# 3. Preview locally in a browser
python3 -m http.server 8080
```

---

## Observatories & Reproducible Pipelines

| Observatory | Web Entry | Pipeline Script(s) | Generated Dataset(s) | Primary Sources |
|---|---|---|---|---|
| **Earth 3D (1995–2026)** | `terre/` | `pipelines/calcul_observatoire_terre.py` | `terre/terre_catalogue.json` | USGS ComCat (`M >= 5.0`), NOAA IBTrACS `v04r01`, NOAA SPC/NCEI Tornadoes, Natural Earth `110m` |
| **Sun 3D** | `soleil/` | `pipelines/calcul_hypotheses_h1_h7.py` | `sparc/hypotheses_h1_h7.json` | ESA Gaia DR3 / GRAVITY, Scholz's star, Gliese 710 |
| **Galaxies & Cosmos 3D (SPARC)** | `sparc/` | `pipelines/calcul_sparc_zero_dogme.py`<br>`pipelines/calcul_aic_bic_residus.py` | `sparc/sparc_models.json`<br>`sparc/statistiques_aic_bic.json` | Lelli, McGaugh & Schombert (2016) — 175 galaxies, 3,391 Doppler points |
| **Elements 3D (IUPAC)** | `elements/` | `pipelines/generer_catalogue_elements.py` | `elements/elements_catalogue.json` | IUPAC (2024), Remick & Helmann (2023), ATSDR/WHO, NIST, IAEA |
| **Zauner SIC-POVM (OQP #23)** | `pipelines/` | `pipelines/solveur_zauner_sic.py` | stdout / optional `--json-out` | IQOQI Vienna OQP #23, Zauner (1999), Appleby (2005), Scott & Grassl (2010) |

All paths in `pipelines/`, `scripts/`, and `tests/` are resolved strictly relative to the repository root (`Path(__file__).resolve().parent.parent`). No external machine paths, private services, or API keys are required.

---

## Repository Layout

```text
.
├── index.html, app.js, favicon.svg, CNAME, .nojekyll
├── terre/                  # Earth 3D observatory, catalogue & NASA/Three.js textures
├── soleil/                 # Sun 3D observatory
├── sparc/                  # SPARC 175-galaxy 3D observatory & statistical JSON outputs
├── elements/               # 118 IUPAC elements 3D observatory & interactive A+B reactor
├── vendor/                 # Vendored Three.js r169 (MIT)
├── pipelines/              # Self-contained pure-Python scientific pipelines + run_all.py
├── scripts/                # Autonomous static site checker & dist packager
├── tests/                  # Automated tests (HTTP, links, safe lab whitelist, reproducibility, licenses)
├── run_tests.py            # One-command test entry point
├── Makefile                # Convenience targets (test, pipelines, check, dist, serve)
├── LICENSE                 # MIT License
├── SOURCES.md              # Full primary data sources, citations & dataset licenses
└── THIRD_PARTY_LICENSES.md # Vendored library & texture license notices
```

---

## Testing & Verification

Running `python3 run_tests.py` (or `make test`) executes all test modules in `tests/`:

- `tests/test_site_statique.py` — local HTTP server checks (HTTP 200 on routes, valid JSON catalogues, zero internal leaks).
- `tests/test_liens_actifs.py` — verifies absolute asset/catalogue URLs compatible with `cleanUrls` hosting.
- `tests/test_labo_sur.py` — verifies the interactive chemical lab whitelist (all pairs catalogued, no explosive or radioactive pair).
- `tests/test_reproductibilite_et_licences.py` — verifies `LICENSE`, `SOURCES.md`, `THIRD_PARTY_LICENSES.md`, zero machine paths or internal markers, zero unused binary artifacts, isolated pipeline execution in a temporary directory, Zauner numerical accuracy, and autonomous static staging (`dist/`).
