# MW05 – Gegenläufige sinusförmige und stehende Wellen (Python-Testversion)

Separate Entwicklungskopie der bestehenden Python-Simulation (Portal-Blob `de653bed1cf3dd8ee2cba70ace74b42b247e9e6b`). Vorhandene freie Streckenlänge, Amplituden, Wellenlängen, Frequenzen, Ausbreitungsrichtungen, Sinus/Minus-Sinus, fortschreitende Wellenfronten, Überlagerung nur im gemeinsam erreichten Gebiet und 0–200-%-Zeitregler erhalten.

Zusätzlich im scrollbaren linken Bereich:

- Knoten und Bäuche markieren: nur für gleich große, gleichfrequente, gleichwellige Gegenläufer nach vollständiger Überlagerung. Knoten violette Kreuze, Bäuche goldene offene Punkte und gestrichelte Ortsmarken. Die Startformen verschieben das Ortsmuster bei Vorzeichenwechsel einer Welle um λ/4. Bei über 500 Wellenlängen im Ortsfenster sind Marker aus Lesbarkeitsgründen deaktiviert.
- Zeiger am gewählten Ort: Ort in m frei eingeben und bestätigen; vertikale Komponenten entsprechen den aktuellen Auslenkungen, Zeiger drehen gegen den Uhrzeigersinn. Noch nicht eingetroffene Wellen haben am gewählten Ort Nullzeiger. Sichtbarkeit der beiden Wellen und der Summe gilt auch im Zeigerbild.
- Zeitsteuerung bleibt auch im kompakten Fenster unter dem Diagramm sichtbar; Eingaben im linken Bereich können weiter gescrollt werden.

Python 3 mit NumPy, Matplotlib, Tkinter. Start: `python Ueberlagerung_Wellen.py`. Prüfnachweis: tests/test_gui.py, tests/gui-tests.log, tests/gui-results.json und tatsächliche Tk-Screenshots. Keine offizielle Veröffentlichung; persönliche Prüfung ausstehend.
