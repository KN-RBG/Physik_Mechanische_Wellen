# 08 – Schallwellen und Eigenschwingungen von Luftsäulen

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

Bezug: Unterrichtsskript Kapitel 5.8, S. 5-65 und 5-66 (PDF-Seiten 71–72).

Zwei Betriebsarten: fortschreitende harmonische Longitudinalwelle und ideale freie Eigenmoden einer Luftsäule. Die Luftteilchen schwingen längs; die vergrößerte Auslenkung und die Farbgebung für Überdruck/Unterdruck kennzeichnen Verdichtung/Verdünnung. Schalldruck und Schnelle erscheinen in Ortsdiagrammen sowie in fortschreitend gezeichneten Zeitdiagrammen am wählbaren Messort. In der Luftsäule werden Knoten und Hüllen separat zuschaltbar und offene/geschlossene Enden frei kombiniert.

Für eine fortschreitende Welle gilt $\xi=\hat\xi\sin(\omega t-kx)$, $v=\partial_t\xi$ und $\Delta p=-\rho c^2\partial_x\xi=\rho c v$ mit $\rho=1{,}20\,\mathrm{kg/m^3}$. Für Luftsäulen mit geschlossenem linken Ende gilt $\xi=\hat\xi\sin(kx_\mathrm{eff})\cos(\omega t)$, mit offenem linken Ende entsprechend Cosinus. Schalldruck und Schnelle werden daraus abgeleitet. Druckknoten an ideal offenen, Schnelleknoten an starren Enden. Bei gleichartigen Enden $\lambda_n=2L_\mathrm{eff}/n$, bei gemischten Enden $\lambda_n=4L_\mathrm{eff}/(2n-1)$; $f_n=c/\lambda_n$. Die Frequenz ist im Wellenmodus direkt einstellbar, im Luftsäulenmodus ergibt sie sich aus der gewählten Mode und den Randbedingungen. Die idealisierte Eigenmode ist keine erzwungene Resonanzkurve und sagt keine Lautstärke voraus.

Der Skriptbezug $L=0{,}60\,\mathrm{m}$ und Rechenlänge $0{,}63\,\mathrm{m}$ wird durch eine explizit zuschaltbare beispielhafte Endkorrektur von 1,5 cm pro offenem Ende umgesetzt: das geometrische Rohr bleibt 0,60 m lang. Die idealen Druckknoten sind dann an den virtuellen Enden und nicht exakt am realen offenen Rohrende. Die Korrektur ist nicht als allgemeingültiger experimenteller Wert zu verstehen. Ohne Korrektur stimmen beide Längen überein.

- [Eigenständig lauffähige HTML-Testfassung](simulation.html)
- [HTML-Testbericht](HTML_TESTBERICHT.md)
- [HTML-Screenshot fortschreitende Welle](tests/HTML_MW08_Welle_1366x768.png)
- [HTML-Screenshot offene Luftsäule](tests/HTML_MW08_OffenOffen_1366x768.png)
- [HTML-Screenshot gemischte Enden](tests/HTML_MW08_GeschlossenOffen_1366x768.png)
- [Python-Prototyp](schallwellen_luftsaeulen.py)
- [Testbericht](tests/TESTBERICHT.md)
- [Screenshot fortschreitende Welle](tests/MW08_Welle_1366x768.png)
- [Screenshot offene Luftsäule](tests/MW08_OffenOffen_1366x768.png)
- [Screenshot gemischte Enden](tests/MW08_GeschlossenOffen_1366x768.png)

Python 3 mit NumPy, Matplotlib, Tkinter und Pillow; keine Netzwerkverbindung erforderlich. Start: Datei ausführen, z. B. `python schallwellen_luftsaeulen.py`. Prüfungen: `python schallwellen_luftsaeulen.py --test`, `python tests/test_reference.py`, `python tests/test_gui.py` (grafische Sitzung).

Die HTML-Datei startet per Doppelklick vollständig offline; keine Bibliotheken oder Internet erforderlich. Die Darstellung verwendet SVG, Knoten und Hüllen sind unabhängig ein- und ausblendbar. Physikalisches Modell und Bedienelemente entsprechen der freigegebenen Python-Version. Persönliche HTML-/Veröffentlichungsfreigabe am 23.12.2026 erteilt.

**HTML-Testergebnis:** 69/69 tatsächliche Offline-Browserprüfgruppen bestanden. 5.677 Python-Paritätsfälle mit je 12 skalaren Größen und beiden Knotenmengen; 8 Auflösungs-/DPR-Kombinationen und 96 weitere Layout-Randfälle; 21 Screenshots visuell geprüft.

## Offizielle Veröffentlichung

**Status:** Python und HTML persönlich freigegeben; offiziell veröffentlicht am 23.12.2026.

[HTML starten](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/08_schallwellen_luftsaeulen/simulation.html) · [Python herunterladen](https://kn-rbg.github.io/Physik_Mechanische_Wellen/simulationen/08_schallwellen_luftsaeulen/schallwellen_luftsaeulen.py).
