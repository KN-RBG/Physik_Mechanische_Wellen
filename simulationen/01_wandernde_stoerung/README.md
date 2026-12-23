# 01 – Die Welle als wandernde Störung

**Status:** Python-Prototyp entwickelt und getestet; persönliche Freigabe ausstehend. HTML und Veröffentlichung stehen aus.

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
