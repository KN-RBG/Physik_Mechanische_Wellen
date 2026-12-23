# MW04 – HTML-Testbericht (zur persönlichen Prüfung)

Verbindliche Python-Referenz: SHA-256 ea333575d90bd047bc4b5210d0a235343de218212dd1c1e8dcb2965146aa9711. HTML SHA-256 afaf626d6655a8f389f25b14d051c6da8681bda9dcc8e1ab60897b364177cee2. Eigenständige Datei mit eingebettetem HTML, CSS, JS und Canvas; kein Internet oder Zusatzbibliotheken nötig.

**50/50 tatsächlich ausgeführte Offline-Chromium-Prüfgruppen bestanden.** Ausgeführt in Linux/Playwright.

- 72 tatsächlich ausgeführte Python-Referenzzustände × 37 Orte × 3 Wellen inkl. Frontmasken; 7.992 Kurvenwerte, max. absolute Differenz 5,13 · 10⁻¹⁴. 72 Zeigerpaarvergleiche (max. 2,16 · 10⁻¹⁴), 9.216 Samples gegen tatsächlich ausgeführten Python-Audiocallback (max. 9,16 · 10⁻¹⁰, Python-Samples Float32).
- Reale Browserinteraktionen: 10 Einrastfälle einschließlich 0,47 → 0,50 und 0,97 → 1,00 mit numerischer Toleranz; 7 direkte Zahleneingaben mit Dezimalkomma und 5 ungültige Werte; Tastatur ohne Einrasten, Regler, Reset, Einzelanzeigen, 9 Interferenzamplituden einschl. Auslöschung und Halbwerte, gegen den Uhrzeigersinn rotierende Zeiger, Schwebung, laufende/pausierte Animation, tatsächliche WebAudio-Aktivierung.
- 6 Layoutkombinationen (1366×768 bei DPR 1/1,5, 1920×1080 bei DPR 1, 1000×660 bei DPR 1,25, 1280×720 und 390×844 bei DPR 2). Der erste Lauf fand vertikales Scrollen bei vier kleineren Desktopformaten; Diagrammhöhe angepasst und Schrift vergrößert, gesamte Regression wiederholt. Endprüfung kein horizontaler Überlauf, PC vollständig ohne Scrollen. Sechs finale echte Screenshots einzeln visuell geprüft.
- Keine externen Ressourcenabrufe und keine unbehandelten JS-Fehler.

Abweichungen: HTML mit Canvas statt Matplotlib, Browserregler statt Python-Widgets, WebAudio statt sounddevice. Audio verwendet dieselbe Trägerfrequenz und Phase mit gleichem Gainverlauf; physischer Lautsprechertest und persönlicher Windows-/Edge-/Firefox-/Safari-Praxistest nicht durchgeführt. Bei verborgenem Browserfenster wird pausiert; keine Veränderung der Modellgleichung. Reset übernimmt die Python-Parameter-Rücksetzung und erhält die unabhängig gewählte Sichtbarkeit. Direkte Eingaben genau auf dem Reglergitter, Einrasten ausschließlich bei Loslassen des Mausreglers, nicht bei Tastatur oder direkter Zahleneingabe. Die bisherige Web-Fassung war mehrteilig; diese Fassung ist vollständig eigenständig.

Reproduktion: Python 3 mit NumPy, Matplotlib, Playwright und Chromium; tests/test_html.py. Die Datei selbst läuft direkt per Doppelklick. Die Testserie dokumentiert die Offline-Fassung. Persönliche HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt.
