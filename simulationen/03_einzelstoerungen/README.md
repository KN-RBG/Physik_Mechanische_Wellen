# MW03 – Überlagerung gegenläufiger Einzelstörungen

**Entwicklungsstand: Python persönlich freigegeben (23.12.2026); HTML getestet, wartet auf persönliche Freigabe. Nicht offiziell veröffentlicht.**

Bezug: Unterrichtsskript „Mechanische Wellen“, § 5.4.1 (PDF-Seiten 30–32 / Skriptseiten 5-24 bis 5-26). Zwei kompakte, gegenläufige Einzelstörungen durchdringen sich auf einem homogenen idealen Träger, ohne ihre Form zu verändern. Die Einzelprofile und ihre Überlagerung lassen sich unabhängig anzeigen. Am frei wählbaren Beobachtungspunkt werden Elongationen und Schnellen einzeln und als Summe ausgegeben.

- [Python-Prototyp](gegenlaeufige_einzelstoerungen.py) – freigegeben
- [Eigenständig lauffähige HTML-Testfassung](simulation.html) – persönliche HTML-Freigabe ausstehend
- [Python-Testbericht](TESTBERICHT.md)
- [HTML-Testbericht](HTML_TESTBERICHT.md)
- [HTML-Screenshot Start](tests/HTML_MW03_Start_1366x768.png)
- [HTML-Screenshot konstruktive Überlagerung](tests/HTML_MW03_Konstruktiv_1366x768.png)
- [HTML-Screenshot destruktive Überlagerung](tests/HTML_MW03_Destruktiv_1366x768.png)
- [HTML-Screenshot nach der Durchdringung](tests/HTML_MW03_Nach_Begegnung_1366x768.png)

Jeweils Amplitude, Breite, Startort und Berg/Tal einstellbar. Gemeinsame Ausbreitungsgeschwindigkeit im homogenen Träger; Wiedergabetempo separat. Start, Pause, Anfang, Zeitregler und vollständiges Zurücksetzen. Die Fenstergrenzen sind lediglich Bildränder; Reflexion oder periodische Randbedingungen sind nicht Teil dieses Modells.

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter. Eigenständig lauffähige Python-Datei; Modellselbsttest: `python gegenlaeufige_einzelstoerungen.py --test`. Keine externe Datenversorgung. Python: 11/11 Modelltests, 49/49 tatsächliche Tk-GUI-Prüfgruppen und 100.400 unabhängige numerische Vergleichsfälle bestanden. Persönliche Python-Freigabe erteilt.

HTML: **62/62 echte Offline-Browser-Prüfgruppen**, 20.200 Python-Vergleichsfälle mit je sechs Werten, 24 zusätzliche Layout-Randfälle bei vier Auflösungen und kompakte Darstellung mit DPR 2. HTML-Datei speichern und im Browser öffnen; keine Zusatzpakete oder Internetverbindung erforderlich. Persönliche HTML-Prüfung unter Windows im verwendeten Browser ausstehend.

Integration ins zentrale Portal oder offizielle didaktische Veröffentlichung erst nach ausdrücklicher Veröffentlichungsfreigabe.
