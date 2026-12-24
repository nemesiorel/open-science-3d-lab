# Scientific Data Sources, Citations & Licenses

Every numerical dataset presented in **Open Science 3D Lab** is derived from public scientific archives or cited peer-reviewed literature through reproducible Python scripts (`pipelines/`). Raw downloaded archives are cached locally in `data/` (excluded from Git via `.gitignore`) and regenerated on demand from a fresh clone.

---

## 1. Earth 3D Observatory (`terre/terre_catalogue.json`)

**Pipeline:** `pipelines/calcul_observatoire_terre.py`

| Dataset | Producer / Archive | Primary URL | License / Terms | Usage in Observatory |
|---|---|---|---|---|
| Global Earthquakes (`M >= 5.0`, 1995–2026) | USGS Earthquake Hazards Program (ComCat FDSNWS API) | https://earthquake.usgs.gov/fdsnws/event/1/query | Public Domain (U.S. Government Work) | Yearly seismic maps, major events (`M >= 6.5`), tectonic zones, annual/monthly series |
| Global Tropical Cyclones (1995–2026) | NOAA NCEI IBTrACS `v04r01` (`since1980`) | https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.since1980.list.v04r01.csv | Public Domain (U.S. Government Work) | Cyclone tracks, Saffir-Simpson categories, wind/pressure maxima, hemispheric seasonality |
| United States Tornadoes (1995–2025) | NOAA Storm Prediction Center (SPC) | https://www.spc.noaa.gov/wcm/data/1950-2025_actual_tornadoes.csv | Public Domain (U.S. Government Work) | Tornado paths, EF0–EF5 distribution, monthly seasonality (explicitly flagged as US-only coverage) |
| United States Storm Events (2026) | NOAA NCEI Storm Events Database | https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/ | Public Domain (U.S. Government Work) | Confirmed 2026 tornado supplement |
| Global Coastlines & Land Polygons (`110m`) | Natural Earth (`ne_110m_land.geojson`) | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson | Public Domain (CC0 / Natural Earth Terms) | 3D land geometry and point-in-polygon continental soil filter |
| European / French Tornado Reference Links | ESSL / ESWD & Keraunos | https://eswd.eu/ · https://www.keraunos.org/ | External public reference links (not redistributed) | Referenced explicitly to document geographic bias of US-only SPC archives |

**Methodological transparency:**
- Tornado coverage in NOAA SPC/NCEI is strictly United States data; zero African or European tornadoes in that archive reflects sensor/archive coverage, not physical absence.
- Additional comparative sensor/literature indicators embedded in `africa_bias_audit`, `nutrient_budget`, and `dora_sites_metrics` cite WMO GBON/SOFF, UNESCO Science Report (2021), ECMWF ERA5 (Open-Meteo), Yu et al. (*Geophys. Res. Lett.*, 2015), Schumann & Huntrieser (*ACP*, 2007), Albrecht et al. (*BAMS*, 2016), Kelley et al. (*Nature*, 2001), Lissenberg et al. IODP 399 (*Science*, 2024), Chivian & Onstott (*Science*, 2008), Sherwood Lollar et al. (*Nature*, 2013/2016), Belilla et al. (*Nat. Ecol. Evol.*, 2019), Mottl et al. (*G3*, 2003), Kelemen et al. (2020), and Benner et al. (*Curr. Opin. Chem. Biol.*, 2004).

---

## 2. Galaxies & Cosmos 3D — SPARC (`sparc/sparc_models.json`, `sparc/statistiques_aic_bic.json`)

**Pipelines:** `pipelines/calcul_sparc_zero_dogme.py`, `pipelines/calcul_aic_bic_residus.py`

| Dataset | Authors / Source | Primary URL | License / Attribution | Usage in Observatory |
|---|---|---|---|---|
| SPARC Rotation Curves (`Rotmod_LTG.zip`, 175 galaxies, 3,391 Doppler points) | Lelli, McGaugh & Schombert (2016), *AJ* 152, 157 | https://astroweb.cwru.edu/SPARC/Rotmod_LTG.zip | Open public astrophysics archive (scientific citation required) | Baryonic velocity decomposition (`Upsilon_disk = 0.5`, `Upsilon_bul = 0.7`), RAR 1-parameter fit, 2-parameter power-law fit, per-galaxy pseudo-isothermal halo fit |
| SPARC Master Galaxy Table (`SPARC_Lelli2016c.mrt`) | Lelli, McGaugh & Schombert (2016), *AJ* 152, 157 | https://astroweb.cwru.edu/SPARC/SPARC_Lelli2016c.mrt | Open public astrophysics archive (scientific citation required) | Inclination (`Inc`) and quality (`Q`) subsample filters, AIC/BIC comparison, decile residuals, leave-one-galaxy-out CV, 5-fold halo CV, `0.7 r_max` radial extrapolation |

**Methodological transparency:**
- AIC and BIC scores compare penalized goodness-of-fit under shared error variance assumptions and do not constitute proof of a physical theory.
- The Bullet Cluster 3D tab (`sparc/index.html`) is explicitly flagged in `statistiques_aic_bic.json` (`amas_du_boulet.reproduit_quantitativement = false`) as a pedagogical animation rather than a quantitative lensing fit.

---

## 3. Sun 3D & Unified Hypotheses H1–H7 (`soleil/index.html`, `sparc/hypotheses_h1_h7.json`)

**Pipeline:** `pipelines/calcul_hypotheses_h1_h7.py`

- **Galactic rotation & stellar encounters:** ESA Gaia DR3 / GRAVITY (`R0 = 8.2 kpc`, `V0 = 233 km/s`), Oort (1927), Mamajek et al. (2015 — Scholz's star), Berski & Dybczyński / Bailer-Jones (2016/2022 — Gliese 710).
- **Giant impact & debris:** Stewart & Leinhardt (*ApJ*, 2012), Jackson & Wyatt (*MNRAS*, 2012), Canup & Asphaug (*Nature*, 2001), Kegerreis et al. (*ApJL*, 2022).
- **Mass extinctions DFT:** Raup & Sepkoski (*Science*, 1982) — explicitly notes statistical limitation on 5 data points.
- **Assembly index benchmark:** Sharma, Czégel, Lachmann, Kempes, Walker & Cronin (*Nature*, 2023).

---

## 4. Elements 3D (`elements/elements_catalogue.json`)

**Pipeline:** `pipelines/generer_catalogue_elements.py` (100% deterministic, offline)

- **Atomic properties (Z = 1..118):** IUPAC Periodic Table of Elements (2024) — https://iupac.org/what-we-do/periodic-table-of-elements/
- **Biological essentiality & speciation:** Remick & Helmann (2023), *The Periodic Table of Life*, *Adv. Microb. Physiol.* — https://doi.org/10.1016/bs.ampbs.2022.11.001 ; McCall et al. (2014), *Cell* — https://doi.org/10.1016/j.cell.2014.05.009
- **Toxicology, chemistry & nuclear data:** ATSDR / WHO Toxicological Profiles (Public Domain), NIST Chemistry WebBook (Public Domain), IAEA LiveChart of Nuclides (Public Reference).

---

## 5. Zauner SIC-POVM Solver (`pipelines/solveur_zauner_sic.py`)

**Pipeline:** `pipelines/solveur_zauner_sic.py` (100% deterministic, pure Python stdlib, single-core `< 1 s` per dimension)

- **Problem statement:** Open Quantum Problem #23 (IQOQI Vienna) — https://oqp.iqoqi.oeaw.ac.at/existence-of-sic-povms
- **Mathematical references:** G. Zauner (PhD thesis, University of Vienna, 1999); D. M. Appleby (*J. Math. Phys.* 46, 052107, 2005); A. J. Scott & M. Grassl (*J. Math. Phys.* 51, 042203, 2010).
