# HTML-Testbericht – MW03: Überlagerung gegenläufiger Einzelstörungen

**Stand:** 23.12.2026. Python persönlich freigegeben. HTML entwickelt und getestet; persönliche HTML- und Veröffentlichungsfreigabe ausstehend.

## Referenz und Umsetzung

Die freigegebene Python-Datei hat SHA-256 `9f0a147af30e4934fb6c1e69add43577ed1c8af879dc4f098d29c21806291bda`. Die HTML-Fassung setzt das Modell in eingebettetem JavaScript, CSS und SVG um. Sie ist ohne Internet und Zusatzbibliotheken lauffähig.

- Zwei kompakte glatte Einzelstörungen gegenläufig auf einem homogenen idealen Träger; positive (Berg) oder negative (Tal) Einzelprofile. Die Profile verändern sich bei der Überlagerung nicht.
- Analytische Auslenkungen und Schnellen nach den Formeln im Python-Testbericht; lineare Addition beider Größen. Das sichtbare Trägerstück ist 20 m lang, die Bildränder reflektieren nicht.
- Die drei räumlichen Kurven (zwei Einzelprofile und Summe) werden synchron und einzeln schaltbar dargestellt. Die fortlaufende Bewegung wird direkt aus dem aktuellen Simulationszeitpunkt berechnet, ohne Schrittintegration.
- Beobachtungspunkt mit lokalen Elongationen und Schnellen, jeweils Einzelwerte und Summe; per synchronisiertem Schieberegler, direkter Eingabe oder Klick im Diagramm einstellbar. Pfeiltasten im fokussierten Diagramm verschieben den Messort fein.
- Neun numerische Parameter, zwei Berg-/Talwahlen, Wiedergabe Start/Pause, Zeitregler, Anfang und vollständiges Zurücksetzen. Änderung von Tempo oder Messort erhält die Phase; Änderung eines physikalischen Pulsparameters beginnt bei null.
- Einheitliche Sans-Schrift, echte Kursivsetzung und Indizes, aufrechte Einheiten, Dezimalkomma und Zehnerpotenzen.

## Tatsächlich ausgeführte Prüfungen

**62/62 Prüfgruppen bestanden.** Ausgeführt in Chromium mit Playwright in virtueller Linux-Umgebung; echte HTML-Datei per `file://`, Netzwerk deaktiviert.

- Physik: 40 deterministisch erzeugte Parameterkombinationen (alle vier Vorzeichenkombinationen), fünf Zeitpunkte und 101 Orte je Kombination, insgesamt **20.200 Ort-Zeit-Fälle mit je sechs Werten** (beide Auslenkungen und Schnellen samt Summen) gegen die ausgeführte Python-Referenz. Maximaler absoluter Auslenkungsfehler 4,441 · 10⁻¹⁶ cm; maximaler Schnellenfehler 7,105 · 10⁻¹⁵ cm/s. Formkonstanz bei Translation, Linearität, kompakte Pulse und glatter Rand, keine Reflexion, konstruktive Überlagerung, destruktive Überlagerung bei bewegtem Träger und Grenzfall Nullamplitude zusätzlich geprüft.
- Bedienung: echte Browserinteraktionen für alle neun Eingabefelder und Regler, ungültige Werte, Berg/Tal, Start/Pause, Simulationszeit, automatisches Ende, Neustart nach Ende, Parameter- und Tempoänderungen, Anfang, vollständiger Reset, alle Sichtbarkeiten sowie Messortwahl per Klick und Tastatur.
- Zeitmessung: reale Browserwiedergabe gegen die beobachteten Klick-Zeitstempel. Finaler Test: Simulationszeit 1,7690 s, gemessener Abstand 1,7691 s. Pause hält die Zeit fest; die Tempoänderung während des Ablaufs erhält den Laufzustand und die aktuelle Phase.
- Grafik: echte Screenshots bei 1920 × 1080, 1366 × 768, 1000 × 645 und 390 × 844; Start, konstruktive/destruktive Überlagerung und nach der Durchdringung. Zusätzlich 1000 × 645 bei DPR 2 (2000 × 1290 Bildpixel). Je sechs Layout-Randfälle bei allen vier Auflösungen (Null-/Kleinst-/Maximalamplitude, Messort an beiden Rändern). Abschließend keine abgeschnittenen Achsenbeschriftungen, keine horizontale Seitenüberbreite, alle Bedienelemente in den getesteten PC-Ansichten sichtbar; Smartphone-Breite nutzt vertikale Anordnung.
- Visuelle Kontrolle und Nachbesserung: In einem ersten Testlauf blieb die intrinsische SVG-Höhe beim Verkleinern der Browseransicht zu groß; Bedienelemente waren erst nach Scrollen sichtbar. Flexbox-Höhen und Mindestmaße wurden korrigiert, danach alle Layoutprüfungen erfolgreich wiederholt. Messortbeschriftung anschließend oberhalb des Achsenbereichs positioniert, Reglerzeilen ausgerichtet und vollständige Regression erneut ausgeführt. Alle Screenshots der Endfassung geprüft.
- Technik: keine externen Ressourcenabrufe und keine unbehandelten JavaScript-Fehler, Konsolenwarnungen oder -fehler.

## Abweichungen zur Python-Version und Einschränkungen

SVG und native Browserregler statt Matplotlib und Tkinter; im Browser adaptive Teilstrichabstände, navyfarbener Titelbereich und kompakte beziehungsweise vertikale Anordnung. Tastaturverschiebung des Messorts ergänzt, ohne die bestehende Funktion zu ändern. Keine festgestellten funktionalen Modellabweichungen. Die tatsächliche Bildwiederholrate kann je nach Gerät variieren, die analytische Simulationszeit bleibt unabhängig. Die physikalischen Grenzen der idealisierten Python-Version gelten weiterhin.

Persönliche Windows-/Edge-/Chrome-Prüfung ausstehend. Die HTML-Testfassung ist nicht offiziell veröffentlicht; Portal und QR-Code werden erst nach ausdrücklicher Veröffentlichungsfreigabe ergänzt.

## Nachvollziehbarkeit
- `tests/test_html.py` – automatisiertes Prüfprogramm; Python, NumPy, Matplotlib, Pillow, Tkinter, Playwright und Chromium; bei Bedarf `CHROMIUM_PATH` auf installierten Chromium-Browser setzen. Ausführung: `python tests/test_html.py`.
- `tests/html-tests.log`, `tests/html-results.json` – Endprüfung.
- `tests/HTML_MW03_*.png` – neun tatsächliche Screenshots.
