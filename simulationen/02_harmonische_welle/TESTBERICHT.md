# Testbericht – MW02 harmonische Wellen (Python)

## Durchgeführt

- **6/6 Modelltests**: Skriptparameter, Ankunftszeit und Ruhezustand; alle 44 Teilchenwerte an den vier Aufgabenzeitpunkten; phasenrichtige Zeiger und Projektion; Periodizität in Raum und Zeit, Grenzwerte und endliche Werte.
- **5/5 unabhängige numerische Referenzfälle:** SciPy DOP853 löst für jedes Teilchen erst nach der Laufzeit eine eigene harmonische Bewegungsgleichung mit Anfangsauslenkung null und Anfangsgeschwindigkeit A·ω. Je Fall 11 Teilchen, je 1.001 Zeitpunkte, davon jeweils auch Geschwindigkeits-/Cosinusvergleich nach Ankunft; insgesamt 55.055 Auslenkungswerte. Maximale absolute Abweichung gegenüber dem analytischen Modell: 3,36·10⁻¹¹ cm.
- **32/32 tatsächliche GUI-Interaktionstests** mit Tkinter/Matplotlib auf Linux/X11 in virtueller Anzeige: Startwerte, alle vier Sprungtasten, gezeichnete Teilchenwerte und progressiver Kurvenaufbau, gültige und ungültige numerische Eingaben, Regler, Grenzwerte, Auswahl und Tausch von Teilchen, Abwahl, Klick im Wellenbild, Zeitsprung per Diagramm, Tempo, Animation anhand realer verstrichener Zeit, Pause, Endbegrenzung, Wiederanlauf, Anfang, kompletter Reset, sichtbare Bedienelemente bei 1000×660 und 1920×1080, keine Callback-Fehler.
- Vier echte GUI-Screenshots bei 1366×768 (Anfang und Skriptzeitpunkt), 1000×660 und 1920×1080 wurden einzeln visuell geprüft. Achsen, Teilchennummern, Farbkonsistenz, Zeiger/Projektionen, Schriften, Indizes, Formeln und Bedienelemente sind sichtbar; keine überlappenden Beschriftungen festgestellt. Nach Optimierung persistent gezeichneter Kurven und MathText-Notation wurden sämtliche Tests erneut ausgeführt und die Screenshots erneut inspiziert.

## Fachlich/theoretisch geprüft

Ausgangswert s(0,0)=0 mit positiver Schnelle; noch nicht erreichte Teilchen bewegen sich nicht. Am Frontort ist s=0 stetig. Phasendifferenz für zwei Orte entspricht −2π·Δx/λ; kontinuierliche Zeigerrotation mathematisch positiv (gegen den Uhrzeigersinn) mit senkrechter Projektion. Harmonicität, konsistente Längeneinheiten (cm), abgeleitete Frequenz und Geschwindigkeit; keine Integrationsinstabilität im analytischen Modell. Idealisierte sofortige Änderung der Schnelle an der Front ist beabsichtigte Modellgrenze.

## Noch ausstehend

Persönlicher Unterrichtstest auf dem Windows-PC, Python-Freigabe; erst dann HTML-Umsetzung mit echten Browserprüfungen. Kein GitHub-Commit, keine Portaländerung, kein QR-Code im Rahmen dieses Auftrags.

## Reproduzierbare Ergebnisse

- `tests/model-tests.log`
- `tests/reference-tests.log` / `tests/test_reference.py`
- `tests/gui-tests.log` / `tests/gui-results.json` / `tests/test_gui.py` / `tests/run_gui_tests.sh`
- `tests/MW02_Start_1366x768.png`
- `tests/MW02_Skript_1366x768.png`
- `tests/MW02_1000x660.png`
- `tests/MW02_1920x1080.png`

Geprüfte Python-Datei SHA-256: `9cfc9423861b8a0c77f3b3327c2628fae08d1aa938c7c91fc33df1da6d73316b`.

**Empfohlener nächster Schritt:** persönliche Prüfung und Python-Freigabe.
