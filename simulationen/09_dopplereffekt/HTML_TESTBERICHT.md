# Testbericht – 09 Akustischer Dopplereffekt, frei positionierbare Quelle und Empfänger (HTML)

23.12.2026 · HTML-Testversion zur persönlichen Freigabe

## Grundlage und Umsetzung

Die HTML-Fassung beruht auf der persönlich freigegebenen 2D-Python-Datei (SHA-256 359ceb660f2d8d48b5baac4f9b3a1c875c84455f67145529a577b729b2d5df1e). Die einzelne Datei startet offline direkt im Browser. Gleiche Modellparameter, Kreisfronten mit festen Emissionsorten und exakten Perioden, analytische Front-/Empfängerschnittpunkte, momentane Frequenz aus der retardierten Ausbreitungsrichtung und Messfrequenz aus tatsächlich angekommenen Fronten. Freie 2D-Anfangspositionen, Positionsdialog und Ziehen beider Punkte, Vorbeiflug-Vorwahl, 80/160/320 ms, automatische Versuchsgrenze nur vor einer tatsächlichen Kollision. Alle normalen und geometrischen Mach-Modi erhalten; bei Ma > 1 geometrisch korrekt konstruierte Tangentialhülle und Winkel, keine gewöhnliche Empfangsfrequenz in diesem Modus.

## Tatsächlich ausgeführte Tests

**83/83 Prüfgruppen bestanden** im realen Offline-Chromium-Browser.

- **1.205 Parameterkonstellationen, 6.025 numerische Zustände**, darunter ursprüngliche kollineare Fälle, umgekehrt angeordnete Quelle/Empfänger, seitliche Abstände, Vorbeiflug, verschobene Quellen- und Empfängerpositionen, unterschiedliche Zeitfenster, 260 zufällig erzeugte Kombinationen sowie Ma 0,8, 1, knapp > 1, 1,4, 2 in beiden Richtungen. Direktvergleich mit der tatsächlich freigegebenen Python-Datei.
- **100.378 Einzelvergleiche tatsächlicher Frontankünfte.** In den geprüften Fällen numerisch identische Ergebnisse (maximal erfasste absolute Differenzen 0) für Ankunftszeit, retardierte Emissionszeit, momentane Frequenz, Front-/Mach-Geometrie. Auch gemessene Frequenz, Wellenlängen, Winkel, Zeitbegrenzung und Klassifikation undefinierter Größen bestanden. Dies beschreibt die gemessene Parität in den Testfällen, keine allgemeine Fehlerfreiheit jedes denkbaren Zustands.
- Unabhängige analytische Sollwerte: Quellenbewegung bei kollinearem Empfänger rechts/links, bewegter Empfänger, stationäre 3–4–5-Laufstrecke sowie Orthogonalität der Mach-Tangente und sin μ = 1/Ma.
- Tatsächliche Browserinteraktionen: Regler/Zahleingaben, Dezimalkomma, ungültige Werte, Modus- und Richtungswechsel, Vorwahlen, Ausgabe und Sichtschalter, Start/Pause/Anfang/Startwerte und laufende Tempoänderung, automatische Kollisionabschaltung, Ma = 0,8/1/1,4 und Richtung umkehrbar. Koordinatendialog übernimmt vier Werte, schützt vor Koinzidenz, echte Pointer-Drags beider grafischen Markierungen; Vorbeiflug vor und nach Passage mit höherer bzw. niedrigerer momentaner Frequenz, tatsächliche Ankünfte sowie retardierte Richtung gezeichnet. Zeitfensterwahl und vollständiger Reset erhalten.
- Sechs zusätzliche Viewport-/DPR-Kombinationen: 1366×768 bei 1,25/1,5/2, 1000×690 bei 1,25, 1920×1080 bei 1,5, 390×844 bei 2. Jeweils tatsächliche Pointer-Drags **beider** Objekte und 24 wiederholte Neuzeichnungen: stabile zwei SVGs, korrektes gleiches x-/y-Maßstabverhältnis, kein horizontaler Überlauf. 3 Live-Fenstergrößenwechsel bestanden. Standardtest 1366×768 bei DPR 1.
- 17 tatsächliche Browser-Screenshots visuell geprüft: Start, Quellenannäherung/-entfernung, bewegter Empfänger, kombinierte Bewegung, Schallmauer, Mach-Kegel in beide Richtungen, Positionsdialog, 2D-Vorbeiflug vor und nach Passage, sowie sechs DPR-/Auflösungsvarianten.
- Offline-Start ohne externe Ressourcen, keine JavaScript-Ausnahme, keine Konsolenwarnung, keine ungültige SVG-Koordinate.

## Abweichungen zur Python-Version / Einschränkungen

Keine beabsichtigte Änderung an der Physik oder Bedienlogik. Rendering über responsives SVG statt Matplotlib, browsernativer Positionsdialog, visuelle Skalierung an die verfügbare Plotfläche angepasst und Pointer-Ereignisse für die Verschiebung. Zusätzlich werden die Anfangskoordinaten direkt unter den Steuerelementen ausgewiesen. Kleinere Geräte scrollen vertikal; die Anwendung ist für Unterrichts-PCs ausgelegt. Keine frei drehbaren Geschwindigkeitsvektoren, kein Wind, keine Beschleunigung, kein Audio und keine nichtlineare Stoßwellenphysik, wie bereits im freigegebenen Python-Prototyp.

Vor dem abschließenden Durchlauf wurde die DPR-Prüfung um tatsächlichen Empfänger-Drag in jeder Auflösung und x-/y-Maßstabsgleichheit ergänzt. Der vollständige Test wurde danach wiederholt. Persönlicher Windows-Browser-Praxistest und Live-GitHub-Pages-Deployment stehen noch aus; keine offizielle Veröffentlichung vorgenommen.

SHA-256 der getesteten HTML-Datei: **15586ce43de77f2761156ccc8dcb5aefcf3e5261c11b5c8c8f1415531a0dea1f**.

Reproduzierbares Testprogramm: test_html.py; Ausgaben: html-tests.log, html-results.json.

**Empfohlener nächster Schritt:** Persönlicher Browser-Praxistest und ausdrückliche Veröffentlichungsfreigabe der HTML-Testversion.
