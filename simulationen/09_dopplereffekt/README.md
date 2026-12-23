# 09 – Akustischer Dopplereffekt

Kursstufe JG1/JG2, Kapitel Mechanische Wellen, Unterrichtsskript §5.9 (PDF S. 73–79, Skript S. 5-67–5-73). Eigenständig ausführbarer Python-Prototyp zur persönlichen Freigabe; noch keine HTML-Version.

## Start

Python 3 mit Tkinter, NumPy und Matplotlib (inkl. Pillow):
```bash
python -m pip install numpy matplotlib
python 09_Akustischer_Dopplereffekt.py
```
Modelltests: `python 09_Akustischer_Dopplereffekt.py --test`. Unabhängiger Geometrietest `test_reference.py` benötigt SciPy; die Simulation selbst nicht. `test_gui.py` prüft das tatsächliche Tkfenster und erstellt Screenshots. Linux-Testumgebung: Xvfb, festgelegte Schriftkonfiguration. `test_entrypoint.sh` prüft zusätzlich den direkten Programmstart.

## Fachliches Modell

Ideale punktförmige Quelle in einem unbewegten, homogenen Medium (c = 300–370 m/s), zweidimensionaler Schnitt durch kugelförmige Wellenfronten. Erste Emission bei t = 0, weitere exakt alle T₀ = 1/f₀. Der Radius jeder konkreten Front beträgt c(t−tₙ); der Mittelpunkt bleibt am Emissionsort x_Q(tₙ), nicht an der bewegten Quelle. Die Bewegung der Quelle beeinflusst also die Lage aufeinanderfolgender Maxima, nicht ihre Ausbreitungsgeschwindigkeit.

Die drei Unterschall-Modi unterscheiden:
- Bewegte Quelle, ruhender Empfänger.
- Ruhende Quelle, bewegter Empfänger.
- Beide bewegt; beide Geschwindigkeiten gegenüber dem ruhenden Medium getrennt einstellbar.

Quelle beginnt bei x = 0, Empfänger bei x = 10 m. Positives v_Q bzw. v_B bedeutet Bewegung nach rechts. Weil der Empfänger rechts liegt, bedeutet dabei v_Q > 0 Annäherung der Quelle bzw. v_B < 0 Annäherung des Empfängers. Der Versuch endet nach spätestens 80 ms oder unmittelbar *vor* einer Begegnung. Keine stillschweigende Vorzeichenumkehr nach einer Begegnung, kein schräger Vorbeiflug.

- Wellenlängen in +x- und −x-Richtung: λ₊ = (c−v_Q)/f₀, λ₋ = (c+v_Q)/f₀.
- Empfangsfrequenz rechts: f_B = f₀(c−v_B)/(c−v_Q). Bei ruhender Quelle bleiben beide Wellenlängen gleich, aber der bewegte Empfänger trifft die Wellenmaxima häufiger oder seltener. Bei gleicher Geschwindigkeit beider Körper ist die Empfangsfrequenz gleich der Quellfrequenz.
- Für jede Emission bei tₙ ist der exakte Ankunftszeitpunkt t_B,n = [10 m + (c−v_Q)tₙ]/(c−v_B). Die Ankunftszahl ergibt sich aus diesen individuellen Fronten; die gemessene Frequenz aus dem zeitlichen Abstand der letzten beiden tatsächlich angekommenen Maxima. Vor zwei Ankünften wird kein Messwert behauptet.
- Geschwindigkeiten in den gewöhnlichen Modi: jeweils −250 bis +250 m/s, c ≥ 300 m/s, also garantiert Unterschall.

## Getrennter geometrischer Zusatzmodus: Schallmauer / Mach-Kegel

Machzahl Ma = |v_Q|/c von 0,8 bis 2,0; Richtung nach +x oder −x, Vorwahlen Ma = 0,8, 1, 1,4. Bei Ma = 1 treffen die Wellenfronten geometrisch am aktuellen Quellenort. Bei Ma > 1 wird die gemeinsame Tangentialhülle (Mach-Kegel im zweidimensionalen Schnitt) mit Halbwinkel sin μ = c/|v_Q| gezeichnet. Die endlichen Hüllsegmente laufen von der bewegten Quelle zu den Tangentialpunkten der ältesten emittierten Front. Die umgekehrte Richtung ist spiegelbildlich.

In diesem Zusatzmodus wird kein Empfänger, keine vermeintliche allgemeine Doppler-Frequenz und kein Schockdruck berechnet. Geometrisches lineares Frontmodell, keine nichtlineare Stoßwellenphysik, kein „Durchbrechen“ eines mechanischen Hindernisses. Audio bewusst nicht enthalten: die Darstellung ist eine verlangsamte geometrische Simulation.

## Bedienung

Parameter über Schieberegler und direkte Zahleneingabe; nur im jeweiligen Modus wirksame Parameter sind editierbar. Bewegungs-Vorwahlen für die drei normalen Modi, Mach-Vorwahlen für den Zusatzmodus, Start/Pause, Anfang und vollständige Startwerte. Kreisfronten und Wellenlängenmarkierungen können getrennt ein-/ausgeblendet werden. Exakte Positionen, Wellenlängen, berechnete und gemessene Empfangsfrequenz, Emissions-/Ankunftszahl und reale Ereigniszeitpunkte werden synchron aktualisiert. Tempo 1: 10 ms physikalische Zeit pro realer Sekunde. Eine Parameter- oder Modusänderung startet einen neuen Versuch, Tempoänderung behält den Zeitstand bei. Nach zeitlichem Versuchsende startet die Starttaste einen neuen Durchlauf.

Deutsche Benutzeroberfläche, Dezimalkommas, Zehnerpotenzen, echte Indizes und einheitliche Sans-Schrift. Ausgelegt für Unterrichts-PCs; Bildschirmtests folgen im Testbericht.
