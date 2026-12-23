# HTML-Testbericht – MW08 Schallwellen und Eigenschwingungen von Luftsäulen

**Stand:** 23.12.2026 · Python persönlich freigegeben; HTML-Testfassung entwickelt, persönliche HTML-/Veröffentlichungsfreigabe ausstehend.

## Umsetzung und Modell

Verbindliche Python-Referenz `08_Schallwellen_Luftsaeulen.py`, überprüfter SHA-256 `fc93bd9a98592267f5930e38619c509564708346f48da33be2e1bc545f10bf94`. Die HTML-Version besteht aus genau einer Datei, enthält sämtliche Styles, SVG-Grafik und JavaScript und läuft lokal per Doppelklick ohne Netzwerkverbindung.

- Fortschreitende harmonische Longitudinalwelle: $\xi=\hat\xi\sin(\omega t-kx)$, $v=\partial_t\xi$, $\Delta p=-\rho c^2\partial_x\xi=\rho c v$, also Druck und Schnelle gleichphasig.
- Freie Eigenmoden der Luftsäule: Sinus-/Kosinus-Ortsprofil für geschlossenes/offenes linkes Ende, Zeitterm $\cos(\omega t)$. Druck und Schnelle werden aus den Ableitungen bestimmt. Alle vier offenen/geschlossenen Endkombinationen; Druckknoten an ideal offenen bzw. Schnelleknoten an geschlossenen Enden. Bei gleichartigen Enden $\lambda_n=2L_\mathrm{eff}/n$, bei gemischten Enden $\lambda_n=4L_\mathrm{eff}/(2n-1)$.
- Optionale Endkorrektur von 1,5 cm pro offenem Ende (Skriptbeispiel 0,60 m geometrisch und 0,63 m effektiv bei offen–offen). Knoten liegen dann an idealisierten virtuellen offenen Enden. Keine Behauptung einer allgemeingültigen experimentellen Korrektur.
- Visualisierung: 61 Teilchenorte in drei Reihen, ausschließlich longitudinale Bewegung; blau/rot für Verdünnung/Verdichtung. Auslenkungsvergrößerung begrenzt, damit keine Teilchenkreuzung entsteht. Orts- und progressive Zeitdiagramme von Schalldruck und Schnelle, synchroner Messort. Knoten/Hüllen optional.
- Synchronisierte Slider/Zahleneingaben mit Dezimalkomma, kursive Größen, aufrechte Einheiten, echte Indizes, Zehnerpotenzschreibweise. Modusabhängige Frequenz-/Modeneinstellung. Zeitlupe, Start/Pause/Fortsetzung, automatisches Ende nach 3 Perioden, Anfang und Startwerte. Parameteränderung beginnt bei null, Messort- und Tempoänderungen bewahren Zeit.

## Tatsächlich durchgeführte Tests

**69/69 bestanden.** tatsächliche Offline-Browserprüfgruppen in Chromium/Playwright.

- **Numerisch:** 5.677 deterministische und zufällige Vergleichsfälle mit der tatsächlich ausgeführten Python-Referenz, je 12 skalare Größen (Auslenkung, Schnelle, Schalldruck, Frequenz, Wellenlänge, Periode, effektive Länge, beide effektiven Endlagen, Schnelle- und Druckamplituden, Messort) und beide vollständigen Knotenmengen. Maximale absolute Abweichung 3,55 · 10⁻¹⁵. Randbedingungen an allen vier Endkombinationen, Druck/Schnelle-Verhältnis und Nullamplitude zusätzlich geprüft.
- **Interaktionen:** direkte Eingaben, Slider und Tastatur, ungültige Werte, Moduswahl und vier Rohrformen, ganzzahlige Modeneingabe, Endkorrektur mit virtuellen Enden, Messortänderung, separate Knoten/Hüllen, Start/Pause/Fortsetzen, Tempoänderung in laufender Wiedergabe, automatisches Ende, Neustart und Rücksetzen. Kurven enden tatsächlich bei aktueller Zeit, bei null nur Punkte. Teilchen kreuzen sich nicht.
- **Layout:** 1920 × 1080 (DPR 1), 1366 × 768 (DPR 1, 1,25, 1,5 und 2), 1000 × 690 (DPR 1 und 1,25) sowie 390 × 844 (DPR 2). 96 weitere Randparameterkombinationen geprüft; SVG-Beschriftungen vollständig. Bei der ersten Prüfung führte der Steuerbereich am kompakten Desktop zu 14 px vertikalem Scrollen; Abstände korrigiert und den gesamten Test wiederholt.
- **Technik:** keine externen Ressourcenabrufe und keine unbehandelten JavaScript-/Konsolenfehler. Tatsächliche Screenshots bei allen acht Auflösungs-/DPR-Kombinationen sowie Start, offen–offen, geschlossen–offen und Nullamplitude geprüft.

## Abweichungen zur Python-Version

Die HTML-Darstellung nutzt SVG und browsernative Steuerelemente statt Matplotlib/Tkinter. Diagrammteilstriche und Abmessungen sowie die Farbinterpolation folgen der HTML-Familiengestaltung. Knoten und Hüllen sind separat statt gemeinsam schaltbar. Bei schmalen Bildschirmen wird vertikal umgebrochen. Die physikalischen Modelle, Zeitkonvention, Anfangswerte und Rücksetzlogik sind unverändert. Browserzeit steuert die Wiedergabe unabhängig von Bildwiederholrate; die analytischen Funktionswerte bleiben davon unabhängig.

Nicht simuliert: tatsächliche Luftreibung, Schallabstrahlung, frequenzabhängige Endkorrektur, akustische Lautstärke bzw. erzwungene Resonanz. Persönlicher Windows-/Edge-/Chrome-Praxistest steht aus; Portal, QR-Code und offizielle Übersicht bleiben bis zur Veröffentlichungsfreigabe unverändert.

Reproduzierbar mit Python, NumPy, Matplotlib, Tkinter, Pillow, Playwright und Chromium: `python tests/test_html.py` (bei Bedarf `CHROMIUM_PATH` auf installierte Chromium-Datei setzen). Protokolle `tests/html-tests.log`, `tests/html-results.json`; Screenshots `tests/HTML_MW08_*.png`.
