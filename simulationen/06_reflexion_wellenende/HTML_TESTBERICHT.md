# MW06 – HTML-Testbericht (zur persönlichen Prüfung)

Verbindliche Python-Referenz: SHA-256 `40cac7d08759cc283a4a1ee379227cfcdc2e61064d9fe16ce737391fd8b5a99e`. HTML SHA-256 `0116273b4e6f552f7b0a49f3487ae2572108c9f91266386ef239877683149cea`. Eigenständige Datei mit eingebettetem HTML, CSS, JS und Canvas; kein Internet oder Zusatzbibliotheken nötig.

**73/73 tatsächlich ausgeführte Offline-Chromium-Prüfgruppen bestanden.** Ausgeführt in Linux/Playwright.

- 336 tatsächlich ausgeführte Python-Referenzzustände (drei Signalmodi, beide Randarten und Vorzeichen, vier Längen, sieben Zeiten). 49.728 Kurvenwerte samt Frontmasken; keine Maskendifferenz, max. absolute Abweichung 2,22 · 10⁻¹⁶.
- Reale Browserinteraktionen: alle Signalarten und Randbedingungen, Zeitdirekteingabe, korrekter zeitlicher Aufbau und reflektiertes Vorzeichen, 42 Randwertprüfungen, unabhängige Sichtbarkeit, Signalvorzeichen, Moduswechsel, drei Zahlenfelder mit freier Eingabe/ungültigen Werten, Schritte ±T/8 bzw. ±T_ref/8, Start/Pause und Zeitreset bei erhaltenen Parametern.
- 6 Layoutkombinationen (1366×768 bei DPR 1/1,5, 1920×1080 bei DPR 1, 1000×660 bei DPR 1,25, 1280×720 und 390×844 bei DPR 2). Kein horizontaler Überlauf, auf PC alle Inhalte ohne Scrollen. 12 echte Screenshots einzeln visuell geprüft; Mobilfenster ergänzend mit vertikalem Scrollen. Canvas skaliert auf Pixeldichte.
- Keine externen Ressourcenabrufe und keine unbehandelten JS-Fehler.

Abweichungen: HTML mit Canvas statt Matplotlib und nativen Radiobuttons statt wechselseitigen Checkboxen. Die freigegebene Python-Zeitspanne 0–2 T bzw. T_ref ist maßgebend (frühere veröffentlichte HTML-Fassung: 0–2,5 T); keine Abweichung zum aktuellen Python-Modell. Schritte und Reset wie Python. Sinusform plus kompakter Einzel- und Doppelimpuls; Breite b und Bezugszeit statt Periodendauer im Impulsmodus, konsistente Signale, Blau/Grün stetig verbunden. Nicht geprüft: persönlicher Windows-/Edge-/Firefox-/Safari-Praxistest.

Reproduktion: Python 3 mit NumPy, Matplotlib, Playwright und Chromium; `tests/test_html.py` ausführen. Die Datei selbst läuft direkt per Doppelklick. Die Testserie dokumentiert die Offline-Fassung. Persönliche HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt.
