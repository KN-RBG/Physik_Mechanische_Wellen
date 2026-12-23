# MW03 – Testbericht

## Didaktische und fachliche Einordnung
Unterrichtsskript § 5.4.1 beschreibt den Versuch mit langer Schraubenfeder sowie die additive Interferenz gegenläufiger Störungen: Die Elongationen und Schnellen addieren sich vektoriell; nach der Durchdringung laufen die Störungen unverändert weiter. Die Simulation macht genau diese Merksätze sichtbar. Die harmonische Interferenz und Reflexion werden in anderen Simulationen behandelt.

## Mathematisches Modell
Eindimensionaler idealer homogener Träger mit konstanter Ausbreitungsgeschwindigkeit $c$; keine Dämpfung, keine Dispersion, keine Reflexion. Vorzeichen $\sigma_i\in\{-1,1\}$ (Tal/Berg). Eine kompakte glatte Einzelstörung mit Gesamtbreite $b_i$ ist
$F_i(u)=\sigma_i\hat{s}_i(1+\cos(2\pi u/b_i))/2$ für $|u|<b_i/2$, sonst null; Wert und erste Ableitung sind an beiden Grenzen stetig und null.

$$s_1(x,t)=F_1(x-x_{1,0}-ct),\qquad s_2(x,t)=F_2(x-x_{2,0}+ct),\qquad s=s_1+s_2.$$
$$v_1=-cF'_1,\qquad v_2=+cF'_2,\qquad v=v_1+v_2.$$

Die dargestellten $s$-Werte werden in cm und die lokalen Schnellen in cm/s angegeben; die Ortskoordinate und die Gesamtbreiten in m. Die Ausbreitungsgeschwindigkeit $c$ ist nicht die Teilchengeschwindigkeit $v$. Alle Größen werden analytisch und ohne Schrittintegration berechnet. Der sichtbare Trägerabschnitt reicht von 0 bis 20 m. Der Ablauf endet, wenn beide Störungen das Sichtfenster vollständig verlassen. Die maximale Auslenkungsskala orientiert sich an der Amplitudensumme.

## Tatsächlich ausgeführte Tests
- **11/11 eingebettete Modelltests** (Log `tests/model-tests.log`): Anfang, kompakte Trägerbreite und glatter Rand, Formkonstanz bei Translation, konstruktive und vollständige destruktive Interferenz, unterschiedliche Breiten und Amplituden, Linearität, numerische Zeitableitung der Schnelle, keine Reflexion, Nullamplitude, Eingabegültigkeit.
- **Unabhängiger Referenzvergleich:** 80 deterministisch erzeugte Parameterkombinationen (alle Vorzeichen), 5 Zeitpunkte und 251 Orte pro Kombination = 100.400 Ort-Zeit-Fälle mit je 6 Werten. Als unabhängige Referenz dient eine skalare Sinusquadrat-Pulsform und ein zentraler Differenzenquotient der Zeitabhängigkeit. Protokoll `tests/reference-tests.log`.
- **49/49 tatsächliche Tk-GUI-Prüfgruppen** (Log `tests/gui-tests.log`): native Regler und Eingaben der neun Parameter, Berg/Tal, ungültige Werte, Start/Pause, Zeitfortschritt und automatische Beendigung, Zeitregler, Anfang, Sichtbarkeiten, Messort per Zahl und Mausklick, Tempoerhalt, vollständiger Reset und Abwesenheit von Callback-Fehlern. Exakte Gleichzeitigkeit der Kurven und Messwerte geprüft.
- **Fünf echte Screenshots** (1320 × 716, 1000 × 645 und 1800 × 950) auf einem virtuellen Linux/X11-Desktop aufgenommen, persönlich visuell kontrolliert. Legendeneinblendung zunächst überlagert Kurvenspitzen im kleinen Fenster; anschließend außerhalb der Achsen angeordnet. Übereinanderliegende Einzelkurven durch ergänzende Strichmuster differenziert. Verzögerte DPI-Anpassung von Tk/Matplotlib hatte initial die letzte x-Achsenbeschriftung abgeschnitten; explizite Canvas-Anpassung ergänzt, anschließend vollständige GUI- und Achsprüfung wiederholt. Alle Bedienelemente bei 1000 × 645 sichtbar.

## Grenzen und ausstehende Prüfungen
Die numerischen und logischen Tests wurden tatsächlich ausgeführt, nicht nur theoretisch geprüft. Das idealisierte lineare Modell gilt nicht für große nichtlineare Auslenkungen auf realen Trägern oder dispersive Effekte. Eine ungestörte Durchdringung nach einer Interferenz gilt im Modell unabhängig von der Wahl der Amplituden und Breiten. Persönlicher Windows-Praxistest steht aus; HTML wird erst nach persönlicher Python-Freigabe umgesetzt.

## Reproduzierbarkeit
`python gegenlaeufige_einzelstoerungen.py --test`, `python tests/test_reference.py`. Für die GUI-Prüfung in einer echten oder virtuellen X11-Umgebung: `python tests/test_gui.py`. Abhängigkeiten siehe README. Ausgeführte GUI-Prüfung verwendete Xvfb (1920 × 1080) und Pillow zur tatsächlichen Fensteraufnahme.
