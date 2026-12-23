# Testbericht – 01 Die Welle als wandernde Störung

## Modell und Unterrichtsbezug
Skript §§ 5.1–5.2, PDF S. 7–10. Linear gekoppelte Massepunktkette mit 0,10 m Abstand, Velocity-Verlet (Courant-Zahl 0,09); transversaler gespannter Träger bzw. longitudinale Federkette. Keine Reflexion im sichtbaren Bereich bis zum definierten Versuchsende. Doppelstörung als Berg und Tal, harmonische Anregung mit glattem Einschwingen. Schnelle und Wellengeschwindigkeit sind getrennt. Die diskrete Kette ist schwach dispersiv: Laufzeit x/c und λ ≈ cT sind Kontinuumsnäherungen.

## Tatsächlich durchgeführte Prüfungen
- 8/8 Modelltests, darunter Anfangsruhe, Ableitung des Erregers, Doppelstörung, Laufzeit, Energieerhaltung nach Ende des Pulses, Gleichheit beider Bewegungsmodelle, zeitlicher Kurvenaufbau, ungültige Parameter.
- Modell-Grenzfallprüfung mit 24 Kombinationen (jeweils Endpunkte von Auslenkung, c, Anregungsdauer/Periode sowie alle drei Anregungen): Stabilität, Auslenkungsgrenze und positiver Abstand benachbarter Teilchen auch im longitudinalen Modell.
- Unabhängige adaptive SciPy-DOP853-DGL-Prüfung: 12 Kombinationen und 1.440 Zeitpunkte, innere Massepunkte mit separat formulierter Randanregung. Maximale normierte Abweichung der Auslenkung 0,003545 (0,355 % bezogen auf Maximalauslenkung) und Schnelle 0,004425 (0,443 % bezogen auf harmonische Referenzschnelle). Vergleich mit Kontinuum für λ ≥ 4 m: maximale normierte Auslenkungsabweichung 0,02088. Größte relative lokale Deformation in den Referenzfällen 0,4287, kein Teilchenwechsel.
- GUI-Erstlauf 36/36. Screenshots zeigten abgeschnittene Modellhinweise im schmalen Fenster sowie Randbeschriftungen. Das Layout wurde korrigiert, die Tests zusätzlich verschärft. Courant-Zahl halbiert, gesamte Modellprüfung wiederholt; anschließend Pfeildarstellung und Screenshot der Doppelstörung verbessert und GUI-Test erneut bestanden.
- Finaler GUI-Test: 42/42 Prüfgruppen bestanden. Reale Tk-Interaktionen mit Dropdowns, Eingaben, Reglern, Start/Pause/Fortsetzen, Rücksetzen, Anzeigen, Kurvenaufbau sowie Layout bei 1366×768 virtuellem Desktop und 1000×660 Fenster. Fünf finale Screenshots visuell geprüft.

## Grenzen
Keine reale Unterrichtsfeder, keine quantitative experimentelle Validierung. Die simulierten Pfeillängen kennzeichnen Richtung und relative Schnelle, ohne gemeinsamen Maßstab mit dem c-Pfeil. Die idealisierte Kette besitzt keine Dämpfung; bei kurzen Wellen können kleine Nachschwingungen infolge diskreter Dispersion auftreten. Keine native Windows-GUI-Prüfung; tatsächlich auf Linux/Xvfb bedient. HTML, Portal und Veröffentlichung nicht begonnen.

Empfohlener nächster Schritt: Persönliche Prüfung des Python-Prototyps.
