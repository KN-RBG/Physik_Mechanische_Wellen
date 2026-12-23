# HTML-Testbericht – 01 Die Welle als wandernde Störung

## Stand und Modell
HTML-Fassung nach persönlicher Python-Freigabe; persönliche HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt. Eigenständig lauffähige Browser-Datei ohne externe Abhängigkeit. Freigegebenes Python-Modell unverändert umgesetzt: diskrete lineare Kette mit 721 Massepunkten, 0,10 m Abstand, Velocity-Verlet (Courant-Zahl 0,09), identische glatte Anregung am linken Ende, Einzelimpuls, Doppelimpuls als Berg und Tal, harmonische Anregung. Transversal-/Longitudinaldarstellung; sichtbare 12 m des langen 72-m-Trägers; Ende vor Rückkehr einer Randreflexion.

## Tatsächlich durchgeführte Prüfungen
- 84/84 tatsächliche Browser-Prüfgruppen bestanden (Chromium 158, Linux, lokales file:// bei deaktiviertem Netz).
- Python-Parität: 27 Parameterfälle (24 Grenzfallkombinationen aus Amplitude, c, Anregungsdauer bzw. Periode und drei Anregungen sowie drei Standardfälle). 270 Zustandszeitpunkte bis zum Ende, alle 721 Massepunkte: 194.670 Auslenkungswerte und ebenso viele Schnelle-Werte; dazu Historie, Energie, Zeitschritt, Zeit, Schrittzahl und Versuchsende. Max. absolute Abweichung 5,83 · 10⁻¹⁶ m, 3,26 · 10⁻¹⁴ m/s bzw. 1,42 · 10⁻¹⁴ J bei Punktmasse 1 kg; Historie 5,07 · 10⁻¹⁶ m.
- Anfangsruhe, positive/negative Doppelstörung, Laufzeit, Energie nach Anregung, Gleichheit beider Bewegungsmodelle und positiver longitudinaler Teilchenabstand geprüft.
- Tatsächliche Browserinteraktionen: beide Auswahllisten, vier Regler per Tastatur, direkte Eingaben, ungültige Eingabe, Start/Pause/Fortsetzen, Tempo ohne Zustandsreset, Anfang/Startwerte, getrennte Schnelle- und Ruhelagenschaltung, progressiver Kurvenaufbau, Teilchenkoordinaten, automatische Endabschaltung und Wiederbeginn.
- Layout mit 1366×768/DPR 1, 1920×1080/1, 1000×660/1,25, 1366×768/1,5, 1280×720/2 sowie 390×844/2. Kein horizontaler Überlauf, auf PC alle Bedienelemente und Modellhinweise ohne Scrollen. Achsen-, Legenden- und Kartengrenzen geprüft. Acht finale Screenshots visuell einzeln überprüft.
- Erste Prüfung zeigte eine minimal abgeschnittene horizontale Achsenbeschriftung; anhand der Screenshots außerdem Achsentitelabstand und im kompakten Fenster überlaufenden Modellhinweis korrigiert. Nach Korrekturen und ergänztem Layouttest alle Prüfungen erneut durchgeführt.

## Grenzen und Unterschiede
JavaScript/SVG anstelle von Python/Tk/Matplotlib mit responsiven Karten. Lange Historien werden rein zeichnerisch ausgedünnt; die numerischen Historienwerte und ihre Zeitbasis bleiben unverändert. Kein nativer Windows-Browser, Firefox oder Safari separat bedient; tatsächliche Linux-Chromium-Prüfung mit mehreren DPR-Werten. Physikalische Grenzen wie Python: linearisierte, diskrete Kette mit Dispersion, Kontinuumswerte x/c und λ ≈ cT, Schnellepfeile ohne gemeinsamen Längenmaßstab zum c-Pfeil. Keine experimentelle Validierung. Die dokumentierte Offline-Testserie erfolgte vor der offiziellen Veröffentlichung; Live-Deployment und QR-/Portalprüfung sind getrennte Prüfungen.

## Reproduktion
`python -m pip install playwright numpy matplotlib`; `python -m playwright install chromium`; `python tests/test_html_01.py`. Optional CHROMIUM_EXECUTABLE, --html, --python, --output. Testprotokoll html-tests.log und acht PNG-Screenshots.

Persönliche Veröffentlichungsfreigabe am 23.12.2026 erteilt.
