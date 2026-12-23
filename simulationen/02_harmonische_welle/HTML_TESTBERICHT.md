# HTML-Testbericht – MW02 harmonische Wellen

**Status:** HTML getestet, wartet auf persönliche Freigabe. Die Python-Version wurde persönlich freigegeben. Keine offizielle Veröffentlichung.

## Verbindliche Grundlage

Python-Datei `harmonische_wellen.py`, SHA-256 `9cfc9423861b8a0c77f3b3327c2628fae08d1aa938c7c91fc33df1da6d73316b`.

HTML-Datei `simulation.html`, SHA-256 `4519187623b44f27040b55809625f195f776814c4ec9806f4a93f2753b24f300`.

## Tatsächlich durchgeführt

**53/53 Prüfungen bestanden**, Chromium über Playwright mit deaktiviertem Netzwerkzugriff, Start der tatsächlichen Datei per file://.

- **6.435 numerische Vergleichspunkte** im produktiven Browsermodell: 65 Parametersätze einschließlich Skriptwerten, Wertebereichsgrenzen und 60 zufällig gewählten Parametersätzen; elf Teilchen je neun Zeitpunkte einschließlich Beginn, unmittelbar vor/nach Ankunft, Ankunft, Viertel-/Halb-/Ganzer Periode, zufälligem Zeitpunkt und Zeitfensterende. Vergleich mit der exakt freigegebenen Python-Datei: Auslenkung, ruhender/aktiver Zeiger, Cosinus- und Sinus-Projektion, abgeleitete Frequenz und Geschwindigkeit, Trägerlänge, Zeitfenster. Maximale absolute Auslenkungsabweichung 1,11·10⁻¹⁶ cm.
- Tatsächliche Interaktionen: Startzustand, elf Teilchen, drei getrennte Zeitdiagramme, vier Skriptzeitpunkte mit korrektem Zeigerbeginn, synchronisierte Parameterregler und Zahleneingaben, Dezimalkomma, unzulässige Eingaben und Begrenzung, Auswahl/Tausch/Abwahl der Teilchen, Mausklick in räumlichem und zeitlichem Diagramm, progressive Kurve endet exakt am aktuellen Zeitpunkt (tatsächlicher SVG-Pfad geprüft), direkter Zeitsprung, Zeitregler, Anfang, Start/Pause und Tempo (gegen tatsächlich verstrichene Browseruhr), Ende mit Wiederanlauf, vollständiges Reset.
- **16 Layoutfälle:** 1920×1080, 1366×768, 1000×660, 390×844, jeweils DPR 1 / 1,25 / 1,5 / 2. Alle Desktop-Bedienelemente und SVG-Diagramme liegen im sichtbaren Fenster, kein horizontaler Überlauf bei schmalen Fenstern. Sieben tatsächliche Screenshots der endgültigen Version wurden einzeln visuell geprüft, inklusive FHD, Standard-PC, kompaktem PC und Smartphone (DPR 2). Der anfangs erkannte Diagrammüberlauf am kurzen Desktop wurde behoben; nach der Korrektur wurden die Tests vollständig wiederholt.
- Keine JavaScript-/Konsolenfehler und keine Netzwerkzugriffe. Der Portal-Link ist optional und wird beim lokalen Start nicht geladen.

## Übereinstimmung mit Python

Alle Funktionen des freigegebenen Prototyps sind erhalten. Gleiches physikalisches Modell, Parametergrenzen, standardmäßige Auswahl 1/3/9, Zeitpunkte und Startverhalten, drei getrennte progressive Zeitdiagramme, frontabhängige Zeiger, gemeinsame Zeitachse und Rücksetzverhalten. Die Front und die vier Aufgabenzeitpunkte wurden visuell beziehungsweise durch Interaktion überprüft.

Abweichungen sind ausschließlich technische oder darstellerische Anpassungen: HTML-typische Kapitelgestaltung mit lokalem SVG statt Matplotlib, Portal-Link, Formel-/Hinweispanel, adaptiv gewählte Achsenteilung, Farben der Auswahlfelder und responsive Anordnung bei Smartphone-Breite. Der kontinuierliche räumliche Funktionszug enthält im Browser zusätzlich den exakten Frontpunkt als Stützstelle, wodurch der Knick an der Front besonders präzise dargestellt wird. Keine geänderte Physik.

## Reproduzierbarkeit

`tests/test_html.py` (Python 3, Playwright, NumPy, Matplotlib, Pillow, Tkinter sowie verfügbares Chromium):
```bash
CHROMIUM_PATH=/pfad/zu/chromium python tests/test_html.py
```

Die freigegebene Python-Datei muss neben der HTML-Datei (oder lokal im benachbarten Ordner `02`) liegen. Testprotokoll: `tests/html-tests.log`, `tests/html-results.json`. Screenshots: `tests/HTML_MW02_*.png`.

## Noch ausstehend

Persönlicher Unterrichtstest im bevorzugten Windows-Browser und ausdrückliche Veröffentlichungsfreigabe; keine GitHub-Commits, keine Portal- oder QR-Änderungen in diesem Teilauftrag. Andere Browser-Engines wurden nicht praktisch geprüft.

**Empfohlener nächster Schritt:** persönliche HTML-Prüfung mit anschließender ausdrücklicher Veröffentlichungsfreigabe.
