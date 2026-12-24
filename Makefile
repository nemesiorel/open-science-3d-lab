PYTHON ?= python3

.PHONY: help test pipelines pipelines-offline pipelines-full check dist serve

help:
	@echo "Open Science 3D Lab — Commandes disponibles :"
	@echo "  make test              Lance toute la suite de tests en une commande"
	@echo "  make pipelines         Rejoue les pipelines reproductibles (SPARC + Elements + H1-H7 + Zauner + vérif Terre)"
	@echo "  make pipelines-offline Rejoue les pipelines sans accès réseau (catalogues locaux + générateurs déterministes)"
	@echo "  make pipelines-full    Télécharge aussi les 32 ans USGS + NOAA (Terre) et reconstruit tous les JSON"
	@echo "  make check             Vérifie l'intégrité du site statique (chemins relatifs, zéro fuite)"
	@echo "  make dist              Assemble une distribution statique propre dans ./dist"
	@echo "  make serve             Démarre un serveur HTTP local sur http://127.0.0.1:8080"

test:
	$(PYTHON) run_tests.py

pipelines:
	$(PYTHON) pipelines/run_all.py

pipelines-offline:
	$(PYTHON) pipelines/run_all.py --offline

pipelines-full:
	$(PYTHON) pipelines/run_all.py --with-earth-download

check:
	$(PYTHON) scripts/construire_science_lab.py --check-only

dist:
	$(PYTHON) scripts/construire_science_lab.py --stage-dir dist

serve:
	$(PYTHON) -m http.server 8080
