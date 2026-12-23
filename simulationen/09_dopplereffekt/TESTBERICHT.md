# Testbericht – 09 Akustischer Dopplereffekt

23.12.2026 · Python-Prototyp zur persönlichen Freigabe

## Fachliche Prüfung
Das Modell folgt der Unterrichtsreihe §5.9 des Skripts (PDF 73–79, Skript 5-67–5-73). Ruhendes homogenes Medium, kreisförmiger Schnitt durch kugelförmige Wellenfronten, exakte Emissionszeiten, feste Emissionsorte und Radius c(t−tₙ). Die Quelle verändert bei Bewegung die Wellenlängen, nicht die Ausbreitungsgeschwindigkeit. Der Empfänger verändert durch Bewegung bei ruhender Quelle die Ankunftsrate, nicht die Wellenlängen. Die Frequenz ergibt sich für den stabilen kollinearen Fall aus f_B = f₀(c−v_B)/(c−v_Q), wobei das +x-System explizit angezeigt wird. Eine aus Frontankünften gemessene Frequenz erscheint erst nach zwei tatsächlichen Ankünften. Der reguläre Versuch stoppt vor der Begegnung, so dass die Formel nicht fälschlich über einen Vorzeichenwechsel hinweg verwendet wird.

Separate geometrische Behandlung von Ma = 0,8–2 (inkl. v = c und Mach-Kegel mit sin μ = c/|v_Q|), beide Richtungen. Keine gewöhnliche Empfangsfrequenz in diesem Zusatzmodus. Die korrekte gemeinsame Tangentialhülle wird aus der ältesten emittierten Front und aktuellem Quellenort konstruiert.

## Tatsächlich durchgeführt

| Prüfung | Ergebnis |
|---|---:|
| Analytische Modellprüfgruppen einschließlich Gewöhnlicher Dopplereffekt, exakte Emission, Wellenlängen, Ankunftsfrequenz, Begegnung, Ma=1 und Hüllgeometrie | 11/11 |
| Unabhängige numerische geometrische Wurzelsuche der Front-/Empfänger-Schnittpunkte (SciPy Brent) | 775/775 Fälle |
| Einzelne geometrisch überprüfte Frontankünfte | 15.989 |
| Reale Tkinter-/Matplotlib-GUI-Prüfgruppen unter Xvfb | 35/35 |
| Tatsächlicher direkter Start des stand-alone Python-Programms (Tk-Fenster nachgewiesen) | 1/1 |

In der unabhängigen Wurzelsuche wurden drei normale Modi, drei Schallgeschwindigkeiten, drei Frequenzen, jeweils fünf Sender-/Empfängergeschwindigkeiten und 100 zufällige Parameterkonstellationen bis zum jeweils gültigen Versuchsende überprüft. Die maximale absolute Abweichung der exakten Ankunftszeit zur unabhängigen Wurzelsuche beträgt 4,17 · 10⁻¹⁷ s. Sämtliche Ankunftszahlen und aus den Abständen abgeleiteten Frequenzen stimmen innerhalb der angegebenen Prüftoleranz überein. Die normalen Modi liegen garantiert im Unterschall; die Mach-Geometrie gehört nicht zum Empfangsmodell.

Reale GUI-Prüfungen: Startwerte, direkte Zahleneingaben mit Dezimalkomma und Minuszeichen, Regler, ungültige Werte, Vorwahlen und Modi, Sperrung nicht aktiver Felder und synchronisierte Anzeige der wirksamen Geschwindigkeit, progressive Emissionen und Ankünfte, Messfrequenz, separate Sichtschalter, automatisches Ende vor Begegnung, Ma 0,8/1/1,4, Machzahl gegenüber dem ruhenden Medium, umkehrbare Mach-Richtung, geometrische Berührung bei Ma=1 und Tangentialhülle bei Ma>1, Wiedergabetempo, Start/Pause/Anfang und vollständige Startwerte. Keine Tk-Callback-Ausnahmen.

Zehn tatsächliche Screenshots: Start, Quelle nähert sich/entfernt sich, bewegter Empfänger, beide bewegt, Schallmauer, Mach-Kegel in beide Richtungen, kompakt 1000×690 und breit 1920×1080 (Clientfenster 1880×1020). Standard-Client 1326×722 auf 1366×768. Die Screenshots wurden visuell beurteilt. Erkannte Überdeckung von Wellenlängen- und Richtungsmarkierungen, abgeschnittener Empfänger-Timeline-Text und Mach-Hüllgrenzen wurden korrigiert und die Modell-/GUI-Tests vollständig wiederholt.

## Bekannte Einschränkungen / ausstehend

- Modell ist linear-geometrisch, idealisiertes ruhendes Medium und kollineare Bewegung. Kein Wind, kein schräger Vorbeiflug, keine akustische Lautstärke/Audio, keine nichtlinearen Stoßwellen; keine gewöhnliche Frequenzformel auf Überschall übertragen.
- Das Modell stoppt vor einer Begegnung, weshalb ein realer kontinuierlicher Vorbeiflug mit Tonsprung durch separate Annäherungs-/Entfernungs-Vorwahlen dargestellt wird. Die simulierten Frequenzen und Zeiten sind physikalische Größen; die Wiedergabe ist verlangsamt.
- Tatsächlich geprüft unter Linux/Tk/Xvfb. Persönlicher Windows-Praxistest steht aus. Keine HTML- oder Portaländerungen.

SHA-256 der getesteten Python-Datei: `f88aa76689a72f22b7d73c9b551a99252233e59e3f70676c738b6c796d1f39b4`.

Testbelege: model-tests.log, reference-tests.log, gui-tests.log, gui-results.json, entrypoint-tests.log. Reproduzierbar mit den beigefügten Python- und Shell-Testprogrammen. SciPy wird nur für die unabhängige Referenzprüfung benötigt, nicht für die Simulation.

**Empfohlener nächster Schritt:** Persönlicher Windows-Praxistest und Python-Freigabe, erst anschließend HTML-Umsetzung.
