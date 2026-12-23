# 02 – Zeitliche und räumliche Darstellung harmonischer Wellen

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

Grundlage: Unterrichtsskript *Mechanische Wellen*, § 5.3 (PDF-Seiten 11–29), insbesondere Arbeitsblätter zur Zeigerdarstellung und Anwendungsaufgabe (PDF-Seiten 12–17).

## HTML-Testversion

[simulation.html](simulation.html) herunterladen und direkt per Doppelklick im Browser öffnen. HTML, CSS, SVG und JavaScript befinden sich in einer Datei; keine externe Bibliothek oder Internetverbindung erforderlich. Die Darstellung ist für PC optimiert, bei schmalen Fenstern wird sie untereinander angeordnet. Bedienung und Modell entsprechen dem Python-Prototyp; Details und Ergebnisse siehe [HTML_TESTBERICHT.md](HTML_TESTBERICHT.md).

## Python-Start

Python 3 mit NumPy, Matplotlib, Pillow und Tkinter (unter Linux ggf. separat zu installieren):

```bash
python -m pip install numpy matplotlib pillow
python harmonische_wellen.py
```

Die Datei ist eigenständig lauffähig und benötigt keine Netzwerkverbindung.

## Bedienung

- Startwerte wie im Unterrichtsskript: elf Teilchen, Abstand 1 cm, Amplitude 1 cm, Periodendauer 2 s, Wellenlänge 8 cm. Teilchen 1 liegt bei x = 0.
- Die unabhängigen physikalischen Eingaben (Amplitude, Periodendauer, Wellenlänge, Teilchenabstand) sind über Regler oder Eingabefelder einstellbar. Frequenz und Ausbreitungsgeschwindigkeit werden berechnet.
- Oben das räumliche Wellenbild zum aktuellen Zeitpunkt; unten separate zeitliche Verläufe für bis zu drei ausgewählte Teilchen, standardmäßig Nr. 1, 3 und 9. Die Teilchen, ihre Zeitkurven und ihre Zeiger sind farbgleich.
- Teilchen über Auswahlfelder oder Klick im Wellenbild wählen. Mit „–“ ein Teilchen abwählen. Doppelte Auswahl tauscht die beiden Positionen; ein neuer Klick füllt die erste freie Position, sonst ersetzt er den ersten Eintrag.
- Alle drei Zeitdiagramme und Zeiger zeigen dieselbe Zeit. Der Zeiger beginnt erst mit dem Eintreffen der Welle gegen den Uhrzeigersinn zu rotieren. Die Projektion auf die Vertikalachse steht für die momentane Auslenkung (Zeigerkreise normiert).
- Start/Pause, Anfang, Startwerte, Zeitregler und direkte Zeiteingabe; Zeitdiagramme sind auch anklickbar. Die vier Tasten T/2, 3T/4, T, 3T/2 springen direkt zu den Aufgabenzeitpunkten. Tempo verändert nur die Wiedergabegeschwindigkeit. „Anfang“ behält die Einstellungen bei, „Startwerte“ setzt alles zurück.
- Beim Ändern der physikalischen Parameter stoppt die Wiedergabe; die aktuelle Zeit bleibt erhalten, begrenzt auf das neue Zeitfenster. Dieses Fenster reicht mindestens über drei Perioden und mindestens bis zwei Perioden nach Ankunft am letzten Teilchen.

## Modell und didaktische Grenzen

Nach rechts laufende ideal harmonische Transversalwelle mit positivem Sinusstart am Erreger zur Zeit null. Vor der Ankunft `t_x=x/c` bleiben die Teilchen in Ruhelage; danach gilt `s(x,t)=A sin(2π(t/T−x/λ))`. Es gilt `f=1/T`, `c=λf`; für die Anzeige in cm wird konsistent mit cm, s und cm/s gerechnet. Die orange gestrichelte Front liegt bei `x_F=ct`. Der Wellenträger ist idealisiert: keine Dämpfung, Reflexion, Dispersion oder Rückwirkung auf den Erreger. Das Bild ist auf elf markierte Teilchen beschränkt; die kontinuierliche Linie zeigt die idealisierte Wellenfunktion.

## Prüfung

Siehe [TESTBERICHT.md](TESTBERICHT.md), [HTML_TESTBERICHT.md](HTML_TESTBERICHT.md) und [tests](tests/).

```bash
python harmonische_wellen.py --test
python -m pip install scipy   # nur für unabhängigen Referenztest nötig
python tests/test_reference.py
python tests/test_gui.py     # mit aktiver grafischer Oberfläche, mindestens 1920 × 1080 für alle Screenshots
```

## Offizielle Veröffentlichung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

[HTML starten](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/02_harmonische_welle/simulation.html) · [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/02_harmonische_welle/harmonische_wellen.py).
