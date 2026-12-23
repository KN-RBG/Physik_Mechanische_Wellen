# MW05 – Gegenläufige sinusförmige und stehende Wellen (veröffentlicht)

Separate Entwicklungskopie der bestehenden Python-Simulation (Portal-Blob `de653bed1cf3dd8ee2cba70ace74b42b247e9e6b`). Vorhandene freie Streckenlänge, Amplituden, Wellenlängen, Frequenzen, Ausbreitungsrichtungen, Sinus/Minus-Sinus, fortschreitende Wellenfronten, Überlagerung nur im gemeinsam erreichten Gebiet und 0–200-%-Zeitregler erhalten.

Zusätzlich im scrollbaren linken Bereich:

- Knoten und Bäuche markieren: nur für gleich große, gleichfrequente, gleichwellige Gegenläufer nach vollständiger Überlagerung. Knoten violette Kreuze, Bäuche goldene offene Punkte und gestrichelte Ortsmarken. Die Startformen verschieben das Ortsmuster bei Vorzeichenwechsel einer Welle um λ/4. Bei über 500 Wellenlängen im Ortsfenster sind Marker aus Lesbarkeitsgründen deaktiviert.
- Zeiger am gewählten Ort: Ort in m frei eingeben und bestätigen; vertikale Komponenten entsprechen den aktuellen Auslenkungen, Zeiger drehen gegen den Uhrzeigersinn. Noch nicht eingetroffene Wellen haben am gewählten Ort Nullzeiger. Sichtbarkeit der beiden Wellen und der Summe gilt auch im Zeigerbild.
- Zeitsteuerung bleibt auch im kompakten Fenster unter dem Diagramm sichtbar; Eingaben im linken Bereich können weiter gescrollt werden.

Python 3 mit NumPy, Matplotlib, Tkinter. Start: `python Ueberlagerung_Wellen.py`. Prüfnachweis: tests/test_gui.py, tests/gui-tests.log, tests/gui-results.json und tatsächliche Tk-Screenshots. Persönliche HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt.

## HTML-Testversion nach persönlicher Python-Freigabe

[Eigenständig lauffähige HTML-Version](simulation.html) · [HTML-Testbericht](HTML_TESTBERICHT.md). 68/68 Browserprüfgruppen einschließlich 96 Python-Vergleichszuständen, 7.872 Einzelwellenwerten, Zeigerprojektionen und Knoten-/Bauchpositionen bestanden. Reale Browserbilder mit/ohne Zeiger bei 6 Auflösungs-/DPR-Kombinationen und 25/50/100 %. Diagramme passen sich bei jedem Umschalten neu an die tatsächliche Fläche an; keine abgeschnittenen Achsentexte und auf Unterrichts-PCs kein Scrollen. HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt.

## Offizielle Veröffentlichung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

[HTML starten](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/05_stehende_wellen/simulation.html) · [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/05_stehende_wellen/Ueberlagerung_Wellen.py). Die bisherige zentrale Browser-Adresse und der QR-Code bleiben als Weiterleitung erhalten. Frühere Python-Downloads bleiben unverändert.
