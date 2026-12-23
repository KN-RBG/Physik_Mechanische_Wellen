# MW03 – Überlagerung gegenläufiger Einzelstörungen

**Entwicklungsstand: Python entwickelt und getestet; persönliche Python-Freigabe ausstehend. Nicht veröffentlicht.**

Bezug: Unterrichtsskript „Mechanische Wellen“, § 5.4.1 (PDF-Seiten 30–32 / Skriptseiten 5-24 bis 5-26). Zwei kompakte, gegenläufige Einzelstörungen durchdringen sich auf einem homogenen idealen Träger, ohne ihre Form zu verändern. Die Einzelprofile und ihre Überlagerung lassen sich unabhängig anzeigen. Am frei wählbaren Beobachtungspunkt werden Elongationen und Schnellen einzeln und als Summe ausgegeben.

- [Python-Prototyp](gegenlaeufige_einzelstoerungen.py)
- [Testbericht](TESTBERICHT.md)
- [Start](tests/MW03_Start_1320x716.png)
- [Konstruktive Überlagerung](tests/MW03_Konstruktiv_1320x716.png)
- [Destruktive Überlagerung](tests/MW03_Destruktiv_1320x716.png)
- [Nach der Durchdringung](tests/MW03_Nach_Begegnung_1800x950.png)
- [Kompaktes Fenster](tests/MW03_Kompakt_1000x645.png)

Jeweils Amplitude, Breite, Startort und Berg/Tal einstellbar. Gemeinsame Ausbreitungsgeschwindigkeit im homogenen Träger; Wiedergabetempo separat. Start, Pause, Anfang, Zeitregler und vollständiges Zurücksetzen. Die Fenstergrenzen sind lediglich Bildränder; Reflexion oder periodische Randbedingungen sind nicht Teil dieses Modells.

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter. Eigenständig lauffähige Python-Datei; Modellselbsttest: `python gegenlaeufige_einzelstoerungen.py --test`. Keine externe Datenversorgung.

11/11 Modelltests, 49/49 tatsächliche Tk-GUI-Prüfgruppen und 100.400 unabhängige numerische Vergleichsfälle bestanden. Persönlicher Windows-Praxistest und HTML-Fassung ausstehend.
