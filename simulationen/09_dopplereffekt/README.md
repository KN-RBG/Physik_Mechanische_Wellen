# 09 – Akustischer Dopplereffekt (veröffentlicht)

Einzelne, eigenständig ausführbare HTML-Datei `simulation.html`, Umsetzung der persönlich freigegebenen 2D-Python-Fassung. Datei direkt im Browser öffnen; kein Server, keine Internetverbindung, keine externen Bibliotheken nötig. Status: persönlich freigegeben und offiziell veröffentlicht am 23.12.2026.

## Bedienung

Quelle und Empfänger (rot/grün) im Wellenbild mit Maus oder Touch ziehen. Loslassen übernimmt die neue Anfangsposition und beginnt erneut bei t = 0. Der Dialog **Positionen…** ermöglicht x/y-Direkteingaben (−20 bis +20 m) und überprüft Mindestanfangsabstand 0,1 m. **Vorbeiflug** demonstriert eine vorbeibewegte Quelle: Anfang (−6 m, 0), ruhender Empfänger (0, 2 m), Quellgeschwindigkeit +100 m/s und Zeitfenster 160 ms. Die Zeitfenster 80/160/320 ms sind frei wählbar. Bei seitlichem Versatz ist die Passage möglich; nur bei tatsächlicher Kollision wird vorher gestoppt. Horizontale vorzeichenbehaftete Geschwindigkeiten wie in der freigegebenen Python-Version.

Die bisherige Bedienung bleibt erhalten: getrennte Modi (bewegte Quelle, bewegter Empfänger, beide bewegt), Annäherung/Ruhe/Entfernung, vollständige Regler-/Zahleingaben, Start/Pause, Anfang, Startwerte, Tempo, optionale Fronten und horizontale Wellenlängenmarkierungen. Eigenständiger geometrischer Modus Schallmauer/Mach-Kegel mit Ma 0,8–2 und Richtung ±x; Vorwahlen Ma = 0,8, 1, 1,4. Keine gewöhnliche Empfangsfrequenz für den Mach-Modus.

## Fachliches Modell

Identisch zur freigegebenen Python-Version: punktförmige Quelle, ruhendes homogenes Medium, Kreisfronten im zweidimensionalen Schnitt. Jede Front entsteht exakt bei e = n/f₀ am damaligen Quellenort und breitet sich mit c aus. Der Schnitt mit dem bewegten Empfänger wird analytisch aus der Kreisgleichung bestimmt. Zählung und Zeitdiagramm zeigen ausschließlich tatsächliche Emissionen und Ankünfte.

Die gestrichelte grüne Richtung verbindet den **retardierten Emissionsort** mit dem Empfänger zur aktuellen Empfangszeit. Die momentane Empfangsfrequenz beruht auf deren horizontaler Einheitsvektorkomponente n_x, nicht auf der Verbindung zur aktuellen Quelle:
f_B(t) = f₀(c−n_x v_B)/(c−n_x v_Q). Vor Ankunft der ersten Front wird kein momentaner Empfangswert gezeigt. Erst nach mindestens zwei Ankünften wird eine Messfrequenz aus dem Abstand der letzten beiden Fronten angegeben; beim Vorbeiflug kann dieser Intervallwert vom momentanen Wert abweichen. Die ursprünglichen kollinearen Spezialfälle bleiben erhalten. Angezeigte λ₊/λ₋ sind die Wellenlängen entlang der horizontalen Quellenbahn und nicht die lokal allgemeine schräge Wellenlänge.

Im getrennten Mach-Modus wird für Ma > 1 die korrekte geometrische gemeinsame Tangentialhülle (Mach-Halbwinkel sin μ = c/|v_Q|) gezeichnet; bei Ma = 1 berühren sich die Fronten am Quellenort. Kein Audio, kein nichtlineares Stoßwellenmodell.

Das responsive SVG-Rendering zeichnet die Kreisfronten mit exakt gleichem x-/y-Maßstab und unabhängig vom Geräte-Pixelfaktor. Es wird keine Canvas-Backing-Store-Skalierung verwendet. HTML-Dialog statt Tk-Dialog; alle Fachwerte, Modi, Anfangsparameter und Funktionen bleiben erhalten. Deutsche Dezimalkommas, Zehnerpotenzen, echte Indizes und kursiv/roman-Notation wie im Kapitel.

## Testbelege

`test_html.py` führt die tatsächliche Offline-Datei in Chromium aus und vergleicht sie direkt mit der freigegebenen Python-Version. Benötigt NumPy, Matplotlib, Playwright und Chromium; CHROMIUM_PATH kann gesetzt werden. Für Repository-Layout nimmt das Programm `dopplereffekt.py` im übergeordneten Simulationsverzeichnis an; lokal wird alternativ `09_Akustischer_Dopplereffekt.py` geladen. Ergebnisse in `html-tests.log` und `html-results.json`; siehe `HTML_TESTBERICHT.md`.

## Offizielle Veröffentlichung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

[HTML starten](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/09_dopplereffekt/simulation.html) · [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/09_dopplereffekt/09_Akustischer_Dopplereffekt.py).
