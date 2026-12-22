"use strict";
const WORLDS = {
  terre: {
    url: "./terre?v=7",
    kicker: "🌍 Observatoire Terre 3D",
    title: "Séismes, Cyclones & Tornades (1995–2026)",
    see: "La planète Terre en 3D avec les vraies archives mondiales : cercles orange/rouge pour les séismes, spirales bleues pour les cyclones sur les océans, points verts/violets pour les tornades.",
    phys: "Les plaques tectoniques frottent et déclenchent les séismes ; les océans chauds alimentent les cyclones ; la rencontre air chaud / air froid forme les tornades.",
    nums: "32 années de mesures officielles USGS + NOAA IBTrACS + NOAA SPC/NCEI. Zéro donnée inventée : les zones vides montrent aussi les écarts de couverture des capteurs.",
    legend: [["#facc15","Séisme modéré M 5.0–5.9"],["#f43f5e","Méga-séisme M 7.0+ (grande onde)"],["#38bdf8","Cyclone / Ouragan / Typhon"],["#34d399","Tornade (archive libre USA)"]],
    guide: [
      { title: "Tourne librement la planète", text: "Glisse avec la souris pour explorer le globe. Chaque cercle orange est un vrai séisme USGS et chaque spirale bleue un vrai cyclone NOAA.", action: (doc) => setTerreYear(doc, 2011) },
      { title: "2011 · Le méga-séisme du Japon", text: "En 2011, la ceinture de feu du Pacifique s illumine : le méga-séisme de Tohoku (M 9.1) domine l année avec ses répliques.", action: (doc) => clickIn(doc, "[data-preset=\"2011\"]") },
      { title: "2005 · Saison record des ouragans", text: "En 2005, l Atlantique Nord produit une série historique de cyclones majeurs (dont Katrina) alimentés par des eaux très chaudes.", action: (doc) => clickIn(doc, "[data-preset=\"2005\"]") },
      { title: "Comparer 32 ans de données", text: "Active le Mode Labo pour ouvrir les graphiques 1995–2026, les corrélations Python et le tracé complet de chaque cyclone.", action: (doc) => clickIn(doc, "#btn-all-years") }
    ]
  },
  soleil: {
    url: "./soleil?v=7",
    kicker: "☀️ Observatoire Soleil 3D",
    title: "Naissance de notre étoile & Rencontres stellaires",
    see: "En scène 1, un nuage froid s effondre, s aplatit en disque puis allume notre Soleil. En scène 2, le Soleil voyage dans la Voie Lactée et croise d autres étoiles.",
    phys: "Une onde de choc de supernova comprime un nuage d hydrogène. La gravité l effondre en ~100 000 ans ; la fusion nucléaire s allume en moins de 50 millions d années.",
    nums: "Âge du Soleil : 4,6 milliards d années · ~20 orbites galactiques · Étoile de Scholz passée à ~0,8–1,1 al il y a 70 000 ans · Gliese 710 prévue dans +1,34 Ma.",
    legend: [["#fbbf24","Soleil & disque protoplanétaire"],["#38bdf8","Nuage de Oort (~100 000 UA)"],["#fb7185","Étoile de Scholz (−70 000 ans)"],["#f97316","Gliese 710 (+1,34 million d années)"]],
    guide: [
      { title: "1 · Un nuage froid à −260 °C", text: "Tout commence dans un nuage moléculaire géant d hydrogène, d hélium et de poussières d étoiles mortes.", action: (doc) => { clickIn(doc, "#btnScene1"); setSoleilProgress(doc, 0); } },
      { title: "2 · Le disque qui fabrique les planètes", text: "En tournant, la matière s aplatit en un disque protoplanétaire de ~200 UA autour de la jeune protoétoile.", action: (doc) => { clickIn(doc, "#btnScene1"); setSoleilProgress(doc, 450); } },
      { title: "3 · L allumage de la fusion", text: "En moins de 50 millions d années, le cœur devient assez chaud pour fusionner l hydrogène en hélium : le Soleil brille.", action: (doc) => { clickIn(doc, "#btnScene1"); setSoleilProgress(doc, 980); } },
      { title: "4 · Gliese 710 dans +1,34 million d années", text: "Le Soleil n est pas fixe : dans 1,34 Ma, l étoile Gliese 710 traversera le nuage de Oort à 0,20 année-lumière.", action: (doc) => { clickIn(doc, "#btnScene2"); clickIn(doc, "#btnEpochGliese"); } }
    ]
  },
  galaxies: {
    url: "./sparc?v=7",
    kicker: "🌌 Observatoire Galaxies & Cosmos 3D",
    title: "175 Galaxies SPARC & Expériences Cosmiques",
    see: "Une vraie galaxie spirale animée avec ses mesures Doppler réelles. En cliquant sur un élément 3D, sa fiche rapide apparaît directement.",
    phys: "Avec la seule matière visible, les étoiles externes devraient tourner beaucoup plus lentement. En réalité, elles gardent une vitesse élevée — d où le débat Matière Noire vs gravité modifiée.",
    nums: "175 galaxies réelles SPARC (3 391 mesures). Le banc AIC/BIC (accessible en Mode Labo) compare honnêtement Matière visible, loi RAR (1 constante) et Halo (2 paramètres/galaxie).",
    legend: [["#38bdf8","Vitesse réelle mesurée (Doppler)"],["#f97316","Prédiction matière visible seule"],["#a78bfa","Halo de matière noire (Mode Labo)"],["#34d399","Vecteurs de gravité & tissu 3D"]],
    guide: [
      { title: "Le mystère des galaxies trop rapides", text: "Observe les étoiles en périphérie : elles tournent bien plus vite que ne l explique la seule matière visible. Clique un objet 3D pour ouvrir sa fiche.", action: (doc) => setGalaxiesScene(doc, "galaxy") },
      { title: "Lentille gravitationnelle 3D", text: "La masse déforme l espace-temps et courbe la lumière des galaxies situées derrière, créant des arcs lumineux observés par Hubble et JWST.", action: (doc) => setGalaxiesScene(doc, "lensing") },
      { title: "Collision de l Amas du Boulet", text: "Deux amas de galaxies se traversent : le gaz chaud freine au centre tandis que la masse gravitationnelle continue tout droit.", action: (doc) => setGalaxiesScene(doc, "bullet") },
      { title: "De la nébuleuse à la première vie", text: "Remonte −4,56 milliards d années : naissance du Système solaire, impact Terre + Théia, océans et sources hydrothermales. Ouvre le Mode Labo pour le juge AIC/BIC.", action: (doc) => setGalaxiesScene(doc, "genesis") }
    ]
  },
  elements: {
    url: "./elements?v=7",
    kicker: "⚛️ Observatoire Éléments 3D",
    title: "118 Éléments — Réactions, Vivant, Nature & Formes chimiques",
    see: "Les 118 éléments du tableau périodique (de l hydrogène à l oganesson) en 4 vues 3D : Tableau, Sphère Vivant, Réseau de réactions et Réacteur interactif A + B.",
    phys: "Un même élément change totalement d effet selon sa forme chimique (spéciation) : Cl₂ tue en gaz mais Cl⁻ est vital dans le sel ; Pt pur est inerte mais le cisplatine combat le cancer.",
    nums: "118 éléments réels (IUPAC) · 45 réactions cataloguées · ~27 éléments clés du vivant · 19 superlourds (100–118) jamais testés sur une cellule faute de durée de vie.",
    legend: [["#10b981","Indispensable / Oligo-élément du vivant"],["#38bdf8","Bénéfique / Médical / Non essentiel testé"],["#f43f5e","Toxique chimique ou radioactif"],["#a78bfa","Superlourds 100–118 jamais testés"]],
    guide: [
      { title: "1 · Les 118 éléments en 3D", text: "Explore le tableau périodique 3D coloré selon leur statut face au vivant. Clique un cube ou ouvre le Mode Labo pour voir toutes ses formes chimiques.", action: (doc) => clickIn(doc, "#btnModeTable") },
      { title: "2 · La Sphère Vivant ↔ Nature", text: "Au centre les briques indispensables (C, H, N, O, P, S, Na, K, Ca, Fe), en couronne les toxiques et radioactifs, et tout au bord les superlourds 100–118.", action: (doc) => clickIn(doc, "#btnModeSphere") },
      { title: "3 · Le Réseau des Réactions", text: "Visualise les 45 grandes réactions élément-élément qui gouvernent le vivant, la géologie et la médecine.", action: (doc) => clickIn(doc, "#btnModeReseau") },
      { title: "4 · Le Réacteur A + B", text: "Fais réagir deux atomes avec leurs couches électroniques réelles (ex. Na + Cl, Hg + Se, Pt + Cl, Og + C).", action: (doc) => clickIn(doc, "#btnModeReacteur") }
    ]
  }
};
const GALAXIES_SCENE_INFO = {
  galaxy: { title: "Rotation des 175 Galaxies SPARC", see: "Une galaxie spirale animée par les mesures réelles du catalogue SPARC (3 391 points Doppler).", phys: "Les étoiles extérieures devraient ralentir loin du centre ; en réalité leur vitesse reste presque plate.", nums: "175 galaxies · 3 391 mesures. En Mode Labo : juge statistique AIC/BIC, résidus et validation hors échantillon." },
  lensing: { title: "Lentille Gravitationnelle 3D", see: "Des rayons lumineux courbés en arcs géants autour d un amas massif.", phys: "La gravité courbe la trajectoire de la lumière proportionnellement à la masse totale traversée.", nums: "Les étoiles visibles seules n expliquent qu une fraction de la déviation mesurée par Hubble, JWST et Euclid." },
  bullet: { title: "Amas du Boulet (Collision d amas)", see: "Deux amas galactiques qui viennent de se percuter : gaz X freiné au centre, masse gravitationnelle décalée sur les côtés.", phys: "Le gaz ordinaire entre en friction et chauffe ; les galaxies et la masse dominante passent sans collision.", nums: "Test critique pour toute théorie de la gravité : le pic de gravité ne coïncide pas avec le pic de gaz visible." },
  cmb: { title: "Fond Diffus Cosmologique (CMB)", see: "Carte sphérique du rayonnement fossile émis 380 000 ans après le Big Bang.", phys: "Les infimes taches bleues (plus denses) ont donné naissance aux galaxies et aux amas actuels.", nums: "Température moyenne : 2,72548 K (−270,42 °C), écarts de ± 0,00003 K mesurés par COBE, WMAP et Planck." },
  xenon: { title: "Détecteur Souterrain Xénon 3D", see: "Une cuve souterraine de xénon liquide entourée de capteurs de lumière ultra-sensibles.", phys: "Des milliards de particules traversent la Terre ; seul un choc sur un noyau de xénon produit un flash mesurable.", nums: "Le bruit de fond des neutrinos solaires fixe la limite de sensibilité des détecteurs directs." },
  fusion: { title: "Impact Géant Terre + Théia", see: "Collision oblique entre la proto-Terre et un corps de la taille de Mars (Théia) il y a ~4,5 milliards d années.", phys: "Un choc autour de ~45° et ~11 km/s éjecte un disque de débris qui forme la Lune et incline l axe terrestre à 23,44°.", nums: "En Mode Labo : ajuste l angle, la vitesse et l apport en eau/volatils pour tester la fenêtre d or." },
  solar: { title: "Moteur Solaire & Voyage dans la Voie Lactée", see: "Les planètes en orbite autour du Soleil pendant que l ensemble file dans la Galaxie.", phys: "La zone habitable dépend de la distance au Soleil, de l atmosphère et de l inclinaison de l axe.", nums: "Vitesse orbitale solaire : ~233 km/s à 8,2 kpc du centre galactique (ESA Gaia DR3)." },
  genesis: { title: "Genèse : Système Solaire, Terre & 1re Vie", see: "Frise 3D depuis l effondrement solaire (−4,56 Ga) jusqu aux océans et aux premières cellules vivantes.", phys: "Refroidissement de la croûte, condensation de l eau liquide, chimie prébiotique aux sources hydrothermales.", nums: "De 4,56 milliards d années à LUCA : chaque étape est rejouable librement en Mode Labo." },
  pegasi: { title: "51 Pegasi b — Première exoplanète solaire", see: "Une géante gazeuse brûlante collée à son étoile, faisant vaciller légèrement celle-ci par gravité.", phys: "C est cette minuscule oscillation stellaire (vitesse radiale) qui a permis sa découverte en 1995.", nums: "Orbite en seulement 4,23 jours autour de 51 Pegasi (Prix Nobel de physique 2019)." }
};
const frame = document.getElementById("obs-frame");
const loadingPill = document.getElementById("loading-pill");
const subSep = document.getElementById("sub-sep");
const btnSoleil1 = document.getElementById("soleil-s1");
const btnSoleil2 = document.getElementById("soleil-s2");
const selGalScene = document.getElementById("galaxies-scene");
const labBtnStats = document.getElementById("lab-btn-stats");
const labBtnTracks = document.getElementById("lab-btn-tracks");
const btnPlay = document.getElementById("pub-play");
const slider = document.getElementById("pub-slider");
const readout = document.getElementById("pub-readout");
const btnGuide = document.getElementById("btn-guide");
const btnUnderstand = document.getElementById("btn-understand");
const btnLabo = document.getElementById("btn-labo");
const drawer = document.getElementById("understand-drawer");
const backdrop = document.getElementById("drawer-backdrop");
const guideCard = document.getElementById("guide-card");
const state = { world: "terre", galScene: "galaxy", soleilScene: 1, labo: false, understandOpen: false, guideOpen: false, guideIdx: 0 };
function getDoc() { try { return frame.contentDocument || null; } catch (_) { return null; } }
function clickIn(doc, sel) { if (!doc) return; const el = doc.querySelector(sel); if (el) el.click(); }
function setTerreYear(doc, yr) { if (!doc) return; const sl = doc.getElementById("year-slider"); if (sl) { sl.value = String(yr); sl.dispatchEvent(new Event("input", { bubbles: true })); sl.dispatchEvent(new Event("change", { bubbles: true })); } }
function setSoleilProgress(doc, val) { if (!doc) return; const rg = doc.getElementById("range"); if (rg) { rg.value = String(val); rg.dispatchEvent(new Event("input", { bubbles: true })); } }
function setGalaxiesScene(doc, sc) { state.galScene = sc; selGalScene.value = sc; if (doc) { const b = doc.getElementById("scene-" + sc); if (b) b.click(); } renderUnderstand(); syncControlsFromIframe(); }
function injectLayerStyles(doc) {
  if (!doc || !doc.head) return;
  let st = doc.getElementById("obs-public-layer-css");
  if (!st) {
    st = doc.createElement("style");
    st.id = "obs-public-layer-css";
    st.textContent = ".topbar, .story-bar, #btn-hud-float, #btn-restore-hud, #btnMetro, #link-labo-vitrine { display: none !important; } body.pub-decouverte .panel-left, body.pub-decouverte .panel-right, body.pub-decouverte .panel, body.pub-decouverte .hud-bottom, body.pub-decouverte .bottom, body.pub-decouverte .hud, body.pub-decouverte .tour-banner, body.pub-decouverte #tour-spotlight-svg, body.pub-decouverte #agent-drawer { display: none !important; } body.pub-decouverte .info-card { bottom: 84px !important; } body.pub-labo .panel-left, body.pub-labo .panel-right, body.pub-labo .panel { top: 68px !important; max-height: calc(100vh - 152px) !important; } body.pub-labo .hud-bottom, body.pub-labo .bottom { display: none !important; }";
    doc.head.appendChild(st);
  }
  applyLayerMode();
}
function applyLayerMode() {
  const doc = getDoc();
  if (doc && doc.body) { doc.body.classList.toggle("pub-decouverte", !state.labo); doc.body.classList.toggle("pub-labo", state.labo); }
  btnLabo.classList.toggle("active", state.labo);
  btnLabo.setAttribute("aria-pressed", String(state.labo));
  btnLabo.textContent = state.labo ? "🔬 Mode Labo : ON" : "🔬 Mode Labo";
  updateTopContextualControls();
}
function updateTopContextualControls() {
  const isTerre = state.world === "terre", isSoleil = state.world === "soleil", isGal = state.world === "galaxies";
  btnSoleil1.classList.toggle("hidden", !isSoleil);
  btnSoleil2.classList.toggle("hidden", !isSoleil);
  btnSoleil1.classList.toggle("active", state.soleilScene === 1);
  btnSoleil2.classList.toggle("active", state.soleilScene === 2);
  selGalScene.classList.toggle("hidden", !isGal);
  labBtnStats.classList.toggle("hidden", !(isGal && state.labo));
  labBtnTracks.classList.toggle("hidden", !(isTerre && state.labo));
  subSep.classList.toggle("hidden", !(isSoleil || isGal || (isTerre && state.labo)));
}
function renderUnderstand() {
  const cfg = WORLDS[state.world];
  const scInfo = (state.world === "galaxies" && GALAXIES_SCENE_INFO[state.galScene]) || null;
  document.getElementById("dr-kicker").textContent = cfg.kicker;
  document.getElementById("dr-title").textContent = scInfo ? scInfo.title : cfg.title;
  document.getElementById("dr-see").textContent = scInfo ? scInfo.see : cfg.see;
  document.getElementById("dr-phys").textContent = scInfo ? scInfo.phys : cfg.phys;
  document.getElementById("dr-nums").textContent = scInfo ? scInfo.nums : cfg.nums;
  document.getElementById("dr-legend").innerHTML = cfg.legend.map(([col, txt]) => "<div class=\"legend-row\"><span class=\"dot\" style=\"background:" + col + "\"></span><span>" + txt + "</span></div>").join("");
}
function setUnderstand(open) {
  state.understandOpen = open;
  if (open) { renderUnderstand(); setGuide(false); }
  drawer.classList.toggle("open", open);
  backdrop.classList.toggle("open", open);
  btnUnderstand.classList.toggle("active", open);
  btnUnderstand.setAttribute("aria-expanded", String(open));
}
function renderGuideStep() {
  const steps = WORLDS[state.world].guide;
  state.guideIdx = Math.max(0, Math.min(steps.length - 1, state.guideIdx));
  const s = steps[state.guideIdx];
  document.getElementById("gd-step").textContent = "Étape " + (state.guideIdx + 1) + " / " + steps.length;
  document.getElementById("gd-title").textContent = s.title;
  document.getElementById("gd-text").textContent = s.text;
  document.getElementById("gd-prev").disabled = state.guideIdx === 0;
  document.getElementById("gd-next").textContent = (state.guideIdx === steps.length - 1) ? "Terminer ✓" : "Suivant →";
  const doc = getDoc();
  if (doc && typeof s.action === "function") { try { s.action(doc); } catch (_) {} }
}
function setGuide(open) {
  state.guideOpen = open;
  if (open) { setUnderstand(false); state.guideIdx = 0; renderGuideStep(); }
  guideCard.classList.toggle("open", open);
  btnGuide.classList.toggle("active", open);
  btnGuide.setAttribute("aria-expanded", String(open));
}
function configureSliderForWorld() {
  if (state.world === "terre") { slider.min = "1995"; slider.max = "2026"; slider.step = "1"; slider.value = "2011"; readout.textContent = "2011"; btnPlay.textContent = "▶ 1995→2026"; }
  else if (state.world === "soleil") { slider.min = "0"; slider.max = "1000"; slider.step = "5"; slider.value = "0"; readout.textContent = "0 k ans"; btnPlay.textContent = "⏸ Pause"; }
  else { slider.min = "0.1"; slider.max = "3.0"; slider.step = "0.1"; slider.value = "1.0"; readout.textContent = "1.0×"; btnPlay.textContent = "▶ Animer"; }
}
function syncControlsFromIframe() {
  const doc = getDoc(); if (!doc) return;
  if (state.world === "terre") {
    const yEl = doc.getElementById("year-display"), sl = doc.getElementById("year-slider"), pb = doc.getElementById("btn-play");
    if (yEl) readout.textContent = yEl.textContent.trim();
    if (sl && document.activeElement !== slider) slider.value = sl.value;
    if (pb) btnPlay.textContent = pb.textContent.includes("Pause") ? "⏸ Pause" : "▶ Lecture";
  } else if (state.world === "soleil") {
    const cl = doc.getElementById("clock"), rg = doc.getElementById("range"), pb = doc.getElementById("btnPlay");
    if (cl) readout.textContent = cl.textContent.trim();
    if (rg && document.activeElement !== slider) slider.value = rg.value;
    if (pb) btnPlay.textContent = pb.textContent.includes("Pause") ? "⏸ Pause" : "▶ Lecture";
  } else if (state.world === "galaxies") {
    if (state.galScene === "bullet") {
      const sl = doc.getElementById("bullet-slider");
      if (sl) { slider.min = "0"; slider.max = "100"; slider.step = "1"; if (document.activeElement !== slider) slider.value = sl.value; readout.textContent = sl.value + " %"; }
      btnPlay.textContent = "▶ Choc";
    } else if (state.galScene === "fusion") {
      const sl = doc.getElementById("fusion-angle-slider");
      if (sl) { slider.min = "5"; slider.max = "80"; slider.step = "1"; if (document.activeElement !== slider) slider.value = sl.value; readout.textContent = sl.value + "°"; }
      btnPlay.textContent = "🔄 Rejouer";
    } else {
      const sl = doc.getElementById("speed-slider");
      slider.min = "0.1"; slider.max = "3.0"; slider.step = "0.1";
      if (sl && document.activeElement !== slider) slider.value = sl.value;
      readout.textContent = Number(slider.value).toFixed(1) + "×";
      btnPlay.textContent = Number(slider.value) > 0.15 ? "⏸ Lent" : "▶ Vitesse 1×";
    }
  }
}
function switchWorld(w) {
  if (!WORLDS[w]) return;
  state.world = w; state.soleilScene = 1; state.galScene = "galaxy"; selGalScene.value = "galaxy";
  document.querySelectorAll(".world-btn").forEach((b) => b.classList.toggle("active", b.dataset.world === w));
  setGuide(false);
  if (state.understandOpen) renderUnderstand();
  configureSliderForWorld(); updateTopContextualControls();
  loadingPill.classList.add("show");
  frame.src = WORLDS[w].url;
}
frame.addEventListener("load", () => {
  loadingPill.classList.remove("show");
  const doc = getDoc();
  injectLayerStyles(doc);
  if (doc && state.world === "galaxies") {
    const footer = doc.querySelector(".info-footer");
    if (footer && !doc.getElementById("pub-info-labo-link")) {
      const b = doc.createElement("button");
      b.id = "pub-info-labo-link"; b.type = "button"; b.className = "info-nav-btn"; b.textContent = "🔬 Voir les chiffres détaillés";
      b.addEventListener("click", () => { state.labo = true; applyLayerMode(); });
      footer.appendChild(b);
    }
  }
  syncControlsFromIframe();
});
document.querySelectorAll(".world-btn").forEach((b) => b.addEventListener("click", () => switchWorld(b.dataset.world)));
btnSoleil1.addEventListener("click", () => { state.soleilScene = 1; clickIn(getDoc(), "#btnScene1"); updateTopContextualControls(); syncControlsFromIframe(); });
btnSoleil2.addEventListener("click", () => { state.soleilScene = 2; clickIn(getDoc(), "#btnScene2"); updateTopContextualControls(); syncControlsFromIframe(); });
selGalScene.addEventListener("change", () => setGalaxiesScene(getDoc(), selGalScene.value));
labBtnStats.addEventListener("click", () => clickIn(getDoc(), "#btn-stats"));
labBtnTracks.addEventListener("click", () => {
  const doc = getDoc(); if (!doc) return;
  const tr = doc.getElementById("tab-view-tracks"), gl = doc.getElementById("tab-view-globe");
  if (tr && !tr.classList.contains("view-active")) { tr.click(); labBtnTracks.classList.add("active"); }
  else if (gl) { gl.click(); labBtnTracks.classList.remove("active"); }
});
btnPlay.addEventListener("click", () => {
  const doc = getDoc(); if (!doc) return;
  if (state.world === "terre") clickIn(doc, "#btn-play");
  else if (state.world === "soleil") clickIn(doc, "#btnPlay");
  else if (state.galScene === "bullet") clickIn(doc, "#btn-bullet-play");
  else if (state.galScene === "fusion") clickIn(doc, "#btn-fusion-replay");
  else { const sl = doc.getElementById("speed-slider"); if (sl) { sl.value = Number(sl.value) > 0.15 ? "0.1" : "1.0"; sl.dispatchEvent(new Event("input", { bubbles: true })); } }
  setTimeout(syncControlsFromIframe, 60);
});
slider.addEventListener("input", () => {
  const doc = getDoc(); if (!doc) return;
  if (state.world === "terre") { setTerreYear(doc, slider.value); readout.textContent = slider.value; }
  else if (state.world === "soleil") { setSoleilProgress(doc, slider.value); syncControlsFromIframe(); }
  else if (state.galScene === "bullet") { const sl = doc.getElementById("bullet-slider"); if (sl) { sl.value = slider.value; sl.dispatchEvent(new Event("input", { bubbles: true })); } readout.textContent = slider.value + " %"; }
  else if (state.galScene === "fusion") { const sl = doc.getElementById("fusion-angle-slider"); if (sl) { sl.value = slider.value; sl.dispatchEvent(new Event("input", { bubbles: true })); } readout.textContent = slider.value + "°"; }
  else { const sl = doc.getElementById("speed-slider"); if (sl) { sl.value = slider.value; sl.dispatchEvent(new Event("input", { bubbles: true })); } readout.textContent = Number(slider.value).toFixed(1) + "×"; }
});
btnUnderstand.addEventListener("click", () => setUnderstand(!state.understandOpen));
document.getElementById("dr-close").addEventListener("click", () => setUnderstand(false));
backdrop.addEventListener("click", () => setUnderstand(false));
document.getElementById("dr-open-labo").addEventListener("click", () => { setUnderstand(false); state.labo = true; applyLayerMode(); });
btnGuide.addEventListener("click", () => setGuide(!state.guideOpen));
document.getElementById("gd-close").addEventListener("click", () => setGuide(false));
document.getElementById("gd-prev").addEventListener("click", () => { state.guideIdx--; renderGuideStep(); });
document.getElementById("gd-next").addEventListener("click", () => { const len = WORLDS[state.world].guide.length; if (state.guideIdx >= len - 1) setGuide(false); else { state.guideIdx++; renderGuideStep(); } });
btnLabo.addEventListener("click", () => { state.labo = !state.labo; applyLayerMode(); });
window.addEventListener("keydown", (e) => { if (e.key === "Escape") { if (state.understandOpen) setUnderstand(false); if (state.guideOpen) setGuide(false); } });
window.observatoirePublic = { switchWorld, setLabo: (on) => { state.labo = Boolean(on); applyLayerMode(); return state.labo; }, setUnderstand, setGuide, getState: () => ({ ...state }) };
const initWorld = new URLSearchParams(window.location.search).get("world");
if (initWorld && WORLDS[initWorld]) { switchWorld(initWorld); } else { configureSliderForWorld(); updateTopContextualControls(); renderUnderstand(); }
// L'iframe peut finir de charger AVANT que ce script pose son écouteur "load"
// (course trouvée le 30/11 : le bandeau interne restait visible dans le hub).
function rattraperCadre() {
  const doc = getDoc();
  if (!doc) return;
  if (!doc.getElementById("obs-public-layer-css")) injectLayerStyles(doc);
  syncControlsFromIframe();
}
rattraperCadre();
setTimeout(rattraperCadre, 400);
setTimeout(rattraperCadre, 1500);
setInterval(rattraperCadre, 650);

const btnMethods = document.getElementById("btn-methods");
const methodsDrawer = document.getElementById("methods-drawer");
function setMethods(open) {
  if (!methodsDrawer || !btnMethods) return;
  if (open) { setUnderstand(false); setGuide(false); }
  methodsDrawer.classList.toggle("open", open);
  backdrop.classList.toggle("open", open || state.understandOpen);
  btnMethods.classList.toggle("active", open);
  btnMethods.setAttribute("aria-expanded", String(open));
}
if (btnMethods) btnMethods.addEventListener("click", () => setMethods(!methodsDrawer.classList.contains("open")));
document.getElementById("md-close")?.addEventListener("click", () => setMethods(false));
backdrop.addEventListener("click", () => setMethods(false));
window.addEventListener("keydown", (e) => { if (e.key === "Escape") setMethods(false); });
