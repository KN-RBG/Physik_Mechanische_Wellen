# MW06 – Reflexion am festen und losen Ende (veröffentlicht)

Entwicklungskopie der bisherigen Python-Version (Portal-Blob `cf84ff2d1d206728323037d135ef823d49277f85`). Die bekannte Sinus-Konstruktion bleibt unverändert: einlaufende blaue Welle, virtuelle gestrichelte Fortsetzung, reflektierte rote Welle, grüne Überlagerung nur hinter der reflektierten Front. Festes Ende: Vorzeichenumkehr; loses Ende: keine Umkehr. Zeitsteuerung, ±T/8-Schritte, Einzelanzeigen und Reset bleiben erhalten.

Neu: optionaler Einzel- und Doppelimpuls als kompakte Sinusquadrat-Pulse mit stetigem Wert und stetiger erster Ableitung an den Grenzen; zwei getrennte Einzelpulse beim Doppelimpuls. In Impulsmodi ist die eingestellte Länge b die Gesamtbreite des Signals; T_ref=b/c ist eine Bezugszeit, keine harmonische Periode. Positives/negatives Signal wählbar. Reflektiertes Signal mittels Spiegelmethode, mit passendem Vorzeichen am festen/losen Ende. Regler für Zeit, Wellenlänge bzw. Impulsbreite und Tempo mit synchronisierten direkten Zahleneingaben.

Python 3 mit NumPy, Matplotlib, Tkinter. Start: `python reflexion_wellenende.py`. Prüfungen: tests/test_gui.py, tests/gui-tests.log, tests/gui-results.json; tatsächliche Tk-Screenshots für Einzel-/Doppelimpuls an festen/losen Enden sowie kompaktes Fenster. Python persönlich freigegeben am 23.12.2026; persönliche HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt.

## HTML-Testversion

[Simulation im Browser](simulation.html) · [HTML-Testbericht](HTML_TESTBERICHT.md). Eigenständig lauffähige HTML-Datei; offiziell veröffentlicht.

## Offizielle Veröffentlichung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

[HTML starten](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/06_reflexion_wellenende/simulation.html) · [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/06_reflexion_wellenende/reflexion_wellenende.py). Die bisherige zentrale Browser-Adresse und der QR-Code bleiben als Weiterleitung erhalten. Frühere Python-Downloads bleiben unverändert.
