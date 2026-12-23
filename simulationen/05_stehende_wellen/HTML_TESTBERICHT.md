# MW05 – HTML-Testbericht (zur persönlichen Prüfung)

Verbindliche Python-Referenz: SHA-256 516be15076d0f84252fabd57d42937f5f39bd3f641304ee5c08a99af2c3d2365. HTML SHA-256 67af935c9640ba068c549d79d26e36a4474a1a8a5260c2400081173d2438cbd0. Eigenständig lauffähige HTML-Datei (eingebettetes CSS, JavaScript und dynamisches SVG), keine Bibliotheken oder Internetverbindung erforderlich.

**68/68 tatsächlich ausgeführte Offline-Chromium-Prüfgruppen bestanden.** Ausgeführt in Linux/Playwright.

## Fachphysikalische Prüfung

- 96 Parameter-/Zeitkombinationen aus der tatsächlich ausgeführten, freigegebenen Python-Referenz mit 41 Ortswerten pro Fall: 7.872 Einzelwellenwerte und Ankunftsmasken, zugehörige örtliche Überlagerung, Zeiger für beide Wellen und Resultierende (3.936 Orts-/Zeitpunkte); maximale absolute Abweichung 2,22 · 10⁻¹⁶, keine Maskendifferenz. Markerstandorte exakt identisch.
- 25 %, 50 % und 100 % kontrolliert (Standardparameter: Frontlaufstrecken 4 m, 8 m, 16 m), 100 % bedeutet vollständiges Durchlaufen der Strecke durch die langsamere Welle.
- Richtungen und Startformen unverändert, auch gegenläufige Zeiger drehen gegen den Uhrzeigersinn, vertikale Projektion entspricht der jeweiligen lokalen Auslenkung. Vor Eintreffen einer Welle kein Einzelzeiger; lokaler Summenzeiger als physikalische vektorielle Summe der angekommenen Zeiger auch vor vollständiger Überlagerung. Die grüne räumliche Summenkurve beginnt absichtlich erst im gemeinsamen Wellengebiet.
- Knoten und Bäuche nur bei gleich großen (Betrag), gleichwelligen, gleichfrequenten Gegenläufern und erst vollständiger Überlagerung; beide Startformkombinationen verschieben die Orte um λ/4. Negative bzw. null Amplituden, unterschiedliche Wellenlängen/Frequenzen, gleichlaufende Wellen, Zeitgrenzen geprüft. Wie im Python bei mehr als 500 Wellenlängen im Ortsfenster keine Marker.

## Tatsächliche Browserinteraktionen und Darstellung

- Ortsdirekteingabe einschließlich Begrenzung auf 0…L; Zeitregler und neue Prozentdirekteingabe, Animation Start/Pause, Wiederstart 200 %, Werte übernehmen/Neustart, Zurück zum Start ohne Parameter- oder Sichtbarkeitsverlust, Richtungs- und Startformwahl, unabhängige Sichtbarkeit, fehlerhafte Eingaben und anschließende Korrektur.
- 30 Layout-/Umschaltprüfungen in sechs tatsächlichen Viewport-/DPR-Kombinationen: 1366×768 bei DPR 1/1,5, 1920×1080 bei DPR 1, 1000×660 bei DPR 1,25, 1280×720 und 390×844 bei DPR 2. Zweimaliges Ein-/Ausschalten je Kombination, nach jedem Wechsel SVG-Text-Boundingboxen einschließlich Achsentitel und Ticktexte geprüft. Ohne Zeiger nutzt das Ortsdiagramm die volle zugewiesene Breite. Kein abgeschnittener Text; kein horizontaler Überlauf. Bei PC-Fenstern alle Eingaben/Diagramme ohne vertikales Scrollen (Mobilansicht ergänzend gestapelt und scrollbar).
- Erster Test zeigte in vier PC-Größen vertikalen Überlauf. Plot-Höhe korrigiert, Achsenteilung und Position des Zeigertitels verbessert; komplette Regression wiederholt, 68/68 bestanden. 15 finale tatsächliche Screenshots (12 Layoutansichten mit/ohne Zeiger, plus 25/50/100 %) visuell einzeln geprüft.
- Keine externen Ressourcenabrufe und keine unbehandelten JavaScript- oder Konsolenfehler.

## Abweichungen und Ausstehendes

HTML verwendet SVG statt Matplotlib und native Webformulare. Die freie, mit dem Zeitregler synchronisierte Prozentdirekteingabe ist eine praktische zusätzliche Bedienmöglichkeit. Werte werden bei Enter oder „Werte übernehmen / neu starten“ übernommen; ungültige Eingaben verändern den gültigen Modellzustand nicht. Richtungswechsel startet wie Python neu, Startformwahl ändert nur das Vorzeichen. Keine festgestellten fachlichen Abweichungen im geprüften Bereich. Auf extrem kleinen mobilen Fenstern vertikal scrollen; für Unterrichts-PC optimiert. Native Windows-/Edge-/Firefox-/Safari-Praxistests nicht durchgeführt.

Reproduktion: Python 3 mit NumPy, Matplotlib, Tkinter, Playwright und Chromium; tests/test_html.py. HTML-Testversion durch Doppelklick direkt ausführbar. Persönliche Prüfung und ausdrückliche Veröffentlichungsfreigabe ausstehend; keine Änderungen an Live-Simulation, Portal oder QR.
