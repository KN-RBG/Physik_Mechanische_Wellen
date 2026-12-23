# 09 – Akustischer Dopplereffekt

Kursstufe JG1/JG2, Kapitel Mechanische Wellen, Unterrichtsskript §5.9 (PDF S. 73–79, Skript S. 5-67–5-73). Eigenständig ausführbarer Python-Prototyp zur persönlichen Freigabe; noch keine HTML-Version. Überarbeitet nach persönlichem Feedback: Quelle und Empfänger sind nun frei in der zweidimensionalen Ebene positionierbar.

## Start

Python 3 mit Tkinter, NumPy und Matplotlib (inklusive Pillow):
```bash
python -m pip install numpy matplotlib
python 09_Akustischer_Dopplereffekt.py
```
Modelltests: `python 09_Akustischer_Dopplereffekt.py --test`. Unabhängiger Geometrietest `test_reference.py` benötigt SciPy; die Simulation selbst nicht. `test_gui.py` prüft das tatsächliche Tkfenster und erstellt Screenshots. Linux-Testumgebung: Xvfb und festgelegte Schriftkonfiguration. `test_entrypoint.sh` prüft zusätzlich den direkten Programmstart.

## Neu: freie Positionen und Vorbeiflug

- Rote Quellen- und grüne Empfängermarkierung im Wellenbild mit der Maus ziehen. Loslassen übernimmt die neue **Anfangsposition** und beginnt einen neuen Versuch bei t = 0. Das funktioniert auch im pausierten Verlauf; außerhalb des Diagramms wird die Position nicht geändert.
- **Positionen…** öffnet einen Dialog mit vier Zahleneingaben x_Q, y_Q, x_B, y_B (−20 bis +20 m; Mindestanfangsabstand 0,1 m). Frei seitlich oder oberhalb/unterhalb platzieren. Die Geschwindigkeiten bleiben vorzeichenbehaftete horizontale Geschwindigkeiten; keine winkelveränderlichen Trajektorien.
- **Vorbeiflug** demonstriert eine vorbeibewegte Quelle: Anfangsposition (−6 m, 0), ruhender Empfänger (0, 2 m), Quellgeschwindigkeit +100 m/s und Zeitfenster 160 ms. Das Zeitfenster ist zusätzlich auf 80, 160 oder 320 ms einstellbar. Bei seitlichem Versatz ist Durchlaufen des Bereichs des Empfängers möglich. Nur eine tatsächliche Kollision auf gleicher y-Höhe wird vor der Begegnung gestoppt.
- Die gestrichelte grüne Linie zeigt die zur aktuellen Empfangszeit gehörige tatsächliche Ausbreitungsrichtung vom retardierten Emissionsort zum Empfänger. Diese Richtung ist beim Vorbeiflug im Allgemeinen nicht gleich der momentanen Verbindung Quelle–Empfänger.

## Fachliches Modell

Ideale punktförmige Quelle in unbewegtem, homogenem Medium (c = 300–370 m/s), zweidimensionaler Schnitt kugelförmiger Wellenfronten. Emissionen bei tₙ = n/f₀ (erste Front t = 0). Radius c(t−tₙ), Mittelpunkt bleibt am Emissionsort (x_Q(tₙ), y_Q). Die Quellenbewegung beeinflusst die Lage aufeinanderfolgender Maxima, nicht ihre Ausbreitungsgeschwindigkeit.

Die drei Unterschall-Modi unterscheiden bewegte Quelle / ruhenden Empfänger, ruhende Quelle / bewegten Empfänger und beide bewegt. Geschwindigkeiten −250 bis +250 m/s, c ≥ 300 m/s, also garantiert Unterschall. Positive Geschwindigkeit bedeutet Bewegung in +x-Richtung. Die Vorwahlen Annäherung und Entfernung orientieren sich an der relativen horizontalen Position. Startwerte bleiben Quelle (0, 0), Empfänger (10 m, 0), bewegte Quelle +50 m/s und Zeitfenster 80 ms.

**Exakte Frontankunft:** Für eine Emission bei e = tₙ seien Δx = x_B(e)−x_Q(e) und Δy = y_B−y_Q. Die tatsächliche Laufzeit d erfüllt |(Δx, Δy) + (v_B, 0)d| = cd. Daraus

d = [Δx v_B + √((Δx v_B)² + (c²−v_B²)(Δx²+Δy²))] / (c²−v_B²).

Die Ankunft ist bei e+d. Erst tatsächlich angekommene Fronten werden gezählt und dargestellt. Die gemessene Frequenz ist der Kehrwert des Zeitabstands der letzten beiden Ankünfte, erst ab zwei Ankünften angegeben.

**Momentane Frequenz (retardiert):** Für den Beobachtungszeitpunkt t wird analog mit v_Q und der momentanen Differenzposition die retardierte Emissionszeit e = t−d bestimmt. Einheitsvektor n = [r_B(t)−r_Q(e)]/(cd) der Ausbreitung; n_x ist seine horizontale Komponente. Die momentane Empfangsfrequenz lautet f_B(t) = f₀(c−n_x v_B)/(c−n_x v_Q). Vor Ankunft des ersten Signals wird sie nicht angezeigt. Abseits der x-Achse ändert sie sich kontinuierlich; der gemessene Wert aus zwei wirklichen Ankünften ist ein Intervallwert und muss nicht mit dem momentanen Wert identisch sein. Bei kollinearem Empfänger rechts gilt reproduzierbar die ursprüngliche Formel f_B = f₀(c−v_B)/(c−v_Q), bei Empfänger links entsprechend mit umgekehrtem Vorzeichen der Ausbreitungsrichtung. Keine bloße momentane Sichtlinienformel.

Wellenlängen **parallel zur x-Achse durch den Quellenpfad** bleiben λ₊ = (c−v_Q)/f₀ und λ₋ = (c+v_Q)/f₀. Dies sind nicht die lokal allgemeine schräge Wellenlänge; Pfeile beziehen sich ausdrücklich auf die horizontalen Frontabstände.

## Getrennter geometrischer Zusatzmodus: Schallmauer / Mach-Kegel

Machzahl Ma = |v_Q|/c von 0,8 bis 2,0; Richtung nach +x oder −x, Vorwahlen 0,8, 1, 1,4. Quelle auch in diesem Modus frei verschiebbar. Bei Ma = 1 treffen die Wellenfronten am aktuellen Quellenort. Bei Ma > 1 wird die gemeinsame Tangentialhülle (Mach-Kegel im zweidimensionalen Schnitt) mit Halbwinkel sin μ = c/|v_Q| gezeichnet. Endliche Hüllsegmente laufen von der bewegten Quelle zu den Tangentialpunkten der ältesten emittierten Front. Die umgekehrte Richtung ist spiegelbildlich.

Kein Empfänger und keine vermeintliche allgemeine Doppler-Frequenz im geometrischen Zusatzmodus. Lineares Frontmodell ohne nichtlinearen Schockdruck. Audio bewusst nicht enthalten.

## Weitere Bedienung

Schieberegler und direkte Zahleneingaben; nur im jeweiligen Modus aktive Parameter editierbar, Mach-Steuerung ausschließlich im geometrischen Zusatzmodus sichtbar. Start/Pause, Anfang und vollständige Startwerte (einschließlich Positionen und Zeitfenster). Kreisfronten und Wellenlängenmarkierungen getrennt ein-/ausblendbar. Progressive tatsächliche Emissions-/Ankunftszeitpunkte und Zähler, Weg-/Abstandsanzeige. Tempo 1: 10 ms physikalische Zeit pro realer Sekunde. Eine Parameter-, Positions- oder Modusänderung startet einen neuen Versuch, Tempoänderung behält den Zeitstand bei. Nach zeitlichem Versuchsende startet die Starttaste einen neuen Durchlauf.

Deutsche Benutzeroberfläche, Dezimalkommas, Zehnerpotenzen, echte Indizes und einheitliche Sans-Schrift. Ausgelegt für Unterrichts-PCs; Bildschirmtests folgen im Testbericht.
