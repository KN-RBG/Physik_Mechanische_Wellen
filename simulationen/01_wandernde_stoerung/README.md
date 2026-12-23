# 01 – Die Welle als wandernde Störung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

## Unterrichtsbezug

Unterrichtsskript „Mechanische Wellen“, Abschnitte 5.1–5.2 (PDF S. 7–10 bzw. Skript S. 5-1 bis 5-4). Der Erreger setzt nacheinander benachbarte Massepunkte in Bewegung. Ein Einzelimpuls, ein positiver Wellenberg mit folgendem negativen Wellental (Doppelstörung) oder eine harmonische Anregung läuft über den Träger. Die markierten Teilchen mit den Ruhelagen x₁ = 3 m und x₂ = 7 m bleiben in ihrer Umgebung; an ihnen wird die zeitversetzte Bewegung sichtbar. Bei der Transversalwelle verläuft die Bewegung quer, bei der Longitudinalwelle parallel zur Ausbreitungsrichtung. Keine Materie wird im idealisierten linearen Modell mit der wandernden Störung transportiert.

## Modell

Eindimensionale diskrete Kette mit m als Punktmasse, Ruhelagenabstand Δx = 0,10 m und linearer Nachbarkopplung. Für innere Teilchen gilt

    s̈ⱼ = (c/Δx)² · (sⱼ₊₁ − 2sⱼ + sⱼ₋₁).

Die longitudinale Kopplung entspricht linearen Federn mit K = m(c/Δx)². Die transversale Kopplung entspricht der linearen Näherung eines gespannten Trägers (Zugkraft F = m c²/Δx); sie ist ausdrücklich kein Modell ungespannter, axialer Federn, die im transversalen Kleinauslenkungslimit keine lineare Rückstellkraft hätten. Die Gleichung wird mit Velocity-Verlet und Zeitschritt Δt = 0,09 Δx/c integriert.

Der linke Punkt wird als Erreger vorgeschrieben:
- Einzelimpuls: positiver sin²-Impuls von Dauer Δt.
- Doppelimpuls: positiver Impuls und negativer Impuls, mit kurzem Abstand.
- Harmonisch: Sinus mit glattem Einschwingen über eine Periode, danach konstante Maximalauslenkung.

Der sichtbare Teil ist 12 m lang, der berechnete Träger 72 m. Der Versuch endet, bevor eine Reflexion vom fernen festen Ende in den sichtbaren Bereich gelangen kann. Die diskrete Kette besitzt eine (hier geringe) Frequenzdispersion. c ist die Grenzgeschwindigkeit langer Wellen; die gestrichelten Laufzeitmarkierungen x/c und λ ≈ cT stellen Kontinuumswerte dar. Die Schnelle-Pfeile zeigen Richtung und relative Länge; sie besitzen nicht denselben Längenmaßstab wie der Richtungspfeil c. Ortsprofil zeigt stets s über der Ruhelagenkoordinate x, nicht über der momentanen Position.

## Bedienung

Transversal-/Longitudinalwelle; Einzelimpuls, Doppelimpuls und harmonische Anregung; Maximalauslenkung 0,02–0,10 m, c = 1–4 m/s, Impulsdauer bzw. Periode 1,5–4 s, Tempo 0,25–2. Regler und Eingaben synchron. Parameteränderung beginnt einen neuen Versuch, Tempoänderung dagegen nicht. Start/Pause, Zum Anfang, Startwerte. Ruhelagen und markierte Teilchengeschwindigkeiten separat schaltbar. Synchrones Ortsdiagramm und progressiv aufgebaute Zeitdiagramme beider Teilchen. Die rote und grüne Farbe entsprechen den Teilchenpositionen und Zeitkurven; orange kennzeichnet den Erreger.

## Ausführung

Python 3 mit Tkinter, NumPy und Matplotlib. Installation bei Bedarf: `python -m pip install numpy matplotlib`.
`python welle_als_wandernde_stoerung.py` (bzw. lokaler Dateiname `01_Welle_als_wandernde_Stoerung.py`).

Selbsttest: `python welle_als_wandernde_stoerung.py --test`.
Unabhängige Prüfung mit SciPy: `python tests/reference_test.py`.
GUI-Prüfung: `python tests/test_gui.py` auf sichtbarem Desktop bzw. `bash tests/run_gui_tests.sh` (Xvfb).

## Testergebnisse

8/8 Modelltests, 24 Grenzfallkombinationen; 12 unabhängige DOP853-Kombinationen mit 1.440 Zeitpunkten, maximale normierte Abweichung 0,355 % (Auslenkung) und 0,443 % (Schnelle). 42/42 reale GUI-Prüfgruppen bestanden. Fünf finale Screenshots bei zwei PC-Auflösungen visuell geprüft. Keine native Windows-Prüfung.

## Prüfunterlagen

- [Python-Prototyp](welle_als_wandernde_stoerung.py)
- [Testbericht](Testbericht.md), [PDF](tests/MW01_Testbericht.pdf)
- [Doppelstörung](tests/MW01_Doppelimpuls_1366x768.png), [Longitudinalwelle](tests/MW01_Longitudinal_1366x768.png)
- [Kompaktes PC-Fenster](tests/MW01_Transversal_1000x660.png)


## HTML-Testversion

Die selbstständige Browser-Datei `simulation.html` lokal öffnen (keine Installation, Netzwerkverbindung oder externe Bibliothek). Dieselbe diskrete Kette mit Velocity-Verlet und Anregungsfunktionen wie im freigegebenen Python-Prototyp. Die grafische Darstellung erfolgt als SVG; die Oberfläche verwendet responsive Karten. Sämtliche Einstellmöglichkeiten, Start-/Pause-/Reset-Verhalten, Teilchengeschwindigkeiten und Diagramme wurden übernommen. Kein Unterschied am physikalischen Modell.

84/84 tatsächliche Offline-Chromium-Prüfgruppen bestanden. Acht finale Screenshots bei sechs Auflösungs-/DPR-Kombinationen visuell geprüft. Vollständiger Python-Vergleich: 27 Parameterfälle, 270 Zustandszeitpunkte, alle 721 Massepunkte pro Zeitpunkt, 194.670 Auslenkungs- und ebenso viele Schnelle-Werte sowie sämtliche bisherigen Historienzustände und Modellenergie. Maximale absolute Abweichungen 5,83 · 10⁻¹⁶ m bzw. 3,26 · 10⁻¹⁴ m/s; Energie 1,42 · 10⁻¹⁴ J bei angenommener Punktmasse 1 kg.

Reproduzierbarer Browser-Test: `python -m pip install playwright numpy matplotlib`, `python -m playwright install chromium`, `python tests/test_html_01.py`; bei vorhandenem Chromium optional Umgebungsvariable CHROMIUM_EXECUTABLE.

- [HTML-Testversion](simulation.html)
- [HTML-Testbericht](tests/HTML_Testbericht.md) · [PDF](tests/MW01_HTML_Testbericht.pdf) · [Testprotokoll](tests/html-tests.log)
- [Doppelstörung](tests/MW01_HTML_Doppelimpuls_1366x768.png) · [Longitudinalwelle](tests/MW01_HTML_Longitudinal_1366x768.png) · [Kompaktes PC-Fenster](tests/MW01_HTML_1000x660_DPR1_25.png)

## Offizielle Veröffentlichung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

[HTML starten](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/01_wandernde_stoerung/simulation.html) · [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/01_wandernde_stoerung/welle_als_wandernde_stoerung.py).
