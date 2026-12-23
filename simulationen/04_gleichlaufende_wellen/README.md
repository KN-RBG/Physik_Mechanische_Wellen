# MW04 – Gleichlaufende Wellen: Interferenz und Schwebung (veröffentlicht)

Diese separate Entwicklungskopie beruht auf der öffentlich bereitgestellten, lokalisierten Python-Version der bestehenden Simulation (Portal-Blob `7115bd5268104df4a2cbab4c531532c5d7a4566b`). Die freigegebene aktualisierte Fassung ersetzt die bisherige Portalkarte; ihre frühere Browser-Adresse und der QR-Code bleiben erreichbar.

Bedienung wie bisher: zwei rechtslaufende Wellen, verschiebbarer Hörpunkt, Gangunterschied δ von 0 bis 3 λ₀, zwei Amplituden und Frequenzen, einzeln schaltbare Wellen und Gesamtwelle, Zeigerdiagramm, optional hörbarer 400-Hz-Träger, Start/Pause und Reset.

Neu: alle sieben Regler mit synchronisierten Zahleneingaben mit Dezimalkomma. Direkte Werte sind beabsichtigt, Einrasten nur beim Loslassen des Mausreglers. Die Toleranz von ±0,03 λ₀ enthält auch numerisch die Grenzfälle (z. B. 0,47 → 0,50 und 0,97 → 1,00). Dazwischen frei einstellbare 0,01-Schritte; unveränderte Wellen-/Audioformeln und gegen den Uhrzeigersinn rotierende Zeiger. Falsche, nicht endliche oder außerhalb der Bereiche liegende Zahlen werden abgewiesen.

Python 3 mit NumPy, Matplotlib, Tkinter; optional sounddevice. Start: `python gleichlaufende_wellen.py`. Prüfnachweis: tests/test_gui.py, tests/gui-tests.log, tests/gui-results.json; tatsächliche Linux-Tk-Fenster-Screenshots bei 1280×720 und 1000×660. Audioausgabe mathematisch in Callback geprüft, kein physischer Lautsprechertest. Python persönlich freigegeben am 23.12.2026; persönliche HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt.

## HTML-Testversion

[Simulation im Browser](simulation.html) · [HTML-Testbericht](HTML_TESTBERICHT.md). Eigenständig lauffähige HTML-Datei; offiziell veröffentlicht.

## Offizielle Veröffentlichung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

[HTML starten](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/04_gleichlaufende_wellen/simulation.html) · [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/04_gleichlaufende_wellen/gleichlaufende_wellen.py). Die bisherige zentrale Browser-Adresse und der QR-Code bleiben als Weiterleitung erhalten. Frühere Python-Downloads bleiben unverändert.
