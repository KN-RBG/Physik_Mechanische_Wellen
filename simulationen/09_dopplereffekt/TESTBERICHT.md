# Testbericht – 09 Akustischer Dopplereffekt, frei positionierbare Quelle und Empfänger

23.12.2026 · Überarbeiteter Python-Prototyp zur persönlichen Freigabe

## Fachliche Erweiterung
Nach Nutzerfeedback wurden Quelle und Empfänger frei in der zweidimensionalen Ebene positionierbar gemacht. Direktes Ziehen im Diagramm, zusätzlicher x/y-Eingabedialog, Vorbeiflug-Vorwahl und drei Zeitfenster (80, 160, 320 ms). Horizontale vorzeichenbehaftete Geschwindigkeiten wie bisher; bei y-Versatz freie Passage, bei tatsächlicher kollinearer Kollision Stopp vorher. Die Startwerte der Ursprungsfassung bleiben erhalten. Mach-Quellenposition ebenfalls verschiebbar; geometrischer Zusatzmodus ohne fiktive gewöhnliche Empfangsfrequenz.

Das Modell folgt der Unterrichtsreihe §5.9 (PDF S. 73–79). Die exakte Ankunftszeit jeder Front wird aus dem Schnitt einer mit c wachsenden Kreisfront um den jeweiligen Emissionsort mit dem bewegten Empfänger analytisch bestimmt. Zusätzlich wird aus der retardierten Emissionszeit und dem tatsächlichen Ausbreitungsvektor n die momentane Frequenz f_B(t) = f₀(c−n_x v_B)/(c−n_x v_Q) berechnet, erst nach Ankunft der ersten Front sichtbar. Gemessene Frequenz ist weiterhin der Kehrwert des Zeitabstands der letzten zwei wirklich angekommenen Fronten. Beim Vorbeiflug variiert die momentane Frequenz; der gemessene Intervallwert kann abweichen. Die ursprünglichen kollinearen Fälle werden reproduziert, die Wellenlängenpfeile entlang der horizontalen Quellenbahn bleiben erhalten. Machzahl Ma = 0,8–2 und geometrische Hüllkurve sin μ = c/|v_Q| getrennt.

## Tatsächlich durchgeführt

| Prüfung | Ergebnis |
|---|---:|
| Analytische ursprüngliche Modellprüfgruppen einschließlich kollinearer Quelle/Empfänger, Fronten, Ma=1 und Hüllgeometrie | 11/11 |
| Unabhängige numerische geometrische Wurzelsuche der Front-/Empfänger-Schnittpunkte (SciPy Brent), alte und neue 2D-Fälle | 1275/1275 |
| Einzelne geometrisch überprüfte Frontankünfte | 40.448 |
| Unabhängige Ableitungs-Vergleiche der momentanen Frequenz anhand der retardierten Emissionszeit | 2649/2649 |
| Reale Tkinter-/Matplotlib-GUI-Prüfgruppen unter Xvfb | 45/45 |
| Direkter Start des stand-alone Python-Programms | 1/1 |

Die unabhängigen Fälle umfassen ursprüngliche 775 kollineare Fälle, umgekehrt angeordnete Quelle/Empfänger, seitliche Abstände, Vorbeiflug, verschobene Quellen und Empfänger, Grenzwerte sowie 260 zufällige 2D-Anordnungen mit zufälligen erlaubten Geschwindigkeiten und Zeitfenstern. Maximale absolute Abweichung der exakten Ankunftszeit zur unabhängigen Wurzelsuche: 3,33 · 10⁻¹⁶ s. Maximale Abweichung der retardierten Emissionszeit: 2,78 · 10⁻¹⁶ s. Maximale Abweichung der momentanen Frequenz von der unabhängigen numerischen Differentiation: 1,33 · 10⁻⁶ Hz. Alle innerhalb der Testtoleranz.

Die tatsächlichen GUI-Prüfungen umfassen weiterhin die bisherigen Betriebsmodi, Regler, Direkteingaben, Vorwahlen, Wellenfronten, Messwerte, Zeitablauf, Mach-Teil, Wiedergabe und vollständiges Rücksetzen. Zusätzlich: vier x/y-Eingabefelder im Dialog, Zurückweisung identischer Positionen, echtes Ziehen beider grafischen Markierungen (Matplotlib-Mausereignisse im realen Tk-Fenster), Vorbeiflug-Vorwahl, retardierte Ausbreitungsrichtung, Ankunftsmessung in 2D, Frequenzabsenkung nach dem Vorbeiflug ohne Abbruch, Auswahl des längeren Zeitfensters, versetzte Mach-Quelle und Reset von Positionen und Dauer. Keine Tk-Callback-Ausnahmen.

Tatsächliche Screenshots bei 1326×722 (Standardbildschirm 1366×768), 1000×690 und 1880×1020 (1920×1080): bisherige Modi plus 2D-Vorbeiflug vor und nach Passage sowie kompakte 2D-Darstellung. Visuell wurden u. a. Überlagerung der Beschriftungen bei kleinem 2D-Abstand und zu wenig Raum für Modelltexte korrigiert; Mach-spezifische Bedienelemente sind außerhalb des Mach-Modus ausgeblendet. Die Wirkung der Korrekturen wurde durch erneute reale GUI-Tests und Screenshots überprüft.

## Bekannte Einschränkungen / ausstehend

- Linear-geometrisches Modell, ruhendes Medium und x-gerichtete Geschwindigkeiten; freie zweidimensionale Anfangspositionen, aber keine frei drehbaren Geschwindigkeitsvektoren, Beschleunigung, Wind, Audio oder Stoßwellendruck.
- Momentanfrequenz nicht mit Messfrequenz über ein endliches Ankunftsintervall gleichsetzen; gewöhnliche Frequenzformel nicht in den Mach-Zusatzmodus übertragen.
- Tatsächlich geprüft unter Linux/Tk/Xvfb. Persönlicher Windows-Praxistest steht aus. Keine HTML- oder Portaländerungen.

SHA-256 der getesteten Python-Datei: `359ceb660f2d8d48b5baac4f9b3a1c875c84455f67145529a577b729b2d5df1e`.

Testbelege: model-tests.log, reference-tests.log, gui-tests.log, gui-results.json, entrypoint-tests.log. Reproduzierbar mit den beigefügten Python- und Shell-Testprogrammen. SciPy wird nur für die unabhängige Referenzprüfung benötigt, nicht für die Simulation.

**Empfohlener nächster Schritt:** Persönlicher Praxistest der freien 2D-Positionierung und Python-Freigabe; erst anschließend HTML-Umsetzung.
