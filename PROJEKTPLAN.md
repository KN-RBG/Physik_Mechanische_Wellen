# Projektplan – Mechanische Wellen

Persönlich freigegeben am 23.12.2026. Grundlage: *Phy_Kurs_5std_G8 - 05_Mechanische Wellen_Lehrer.pdf*, Kapitel 5.1–5.9, Skriptseiten 5-1 bis 5-73. Kursstufe JG1/JG2 (G8). Das Unterrichtsskript bleibt privat; hier werden ausschließlich Entwicklungsdateien und eigene Dokumentationen bereitgestellt.

## Unterrichtsreihenfolge

| Nr. | Simulation | Skript | Maßnahme | Didaktisches Ziel |
|---|---|---|---|---|
| 01 | Die Welle als wandernde Störung | 5.1–5.2 (5-1 bis 5-4) | Neu | Lokale Nachbarkopplung im Masse-Feder-Modell; Einzel-, Doppelstörung, harmonische Anregung; Quer-/Längswelle; Teilchenschnelle und Ausbreitungsgeschwindigkeit. |
| 02 | Zeitliche und räumliche Darstellung harmonischer Wellen | 5.3 (5-5 bis 5-23) | Neu | Wellenfront, Orts-/Zeitdiagramme, Zeiger für ausgewählte Teilchen, Skript-Voreinstellung 11 Teilchen, T=2 s, λ=8 cm, Scheitelwert 1 cm. |
| 03 | Überlagerung gegenläufiger Einzelstörungen | 5.4.1 (5-24 bis 5-26) | Neu | Zwei Einzelstörungen, additive Auslenkung/Schnelle, unveränderte Ausbreitung nach Überlagerung. |
| 04 | Gleichlaufende Wellen: Interferenz und Schwebung | 5.4.2–3 (5-27 bis 5-33) | Überarbeitung | Einrasttoleranz bei 0,47 und 0,97 λ korrigieren, direkte Eingaben, Zeiger gegen Uhrzeigersinn, vorhandene Funktionen behalten. |
| 05 | Stehende Wellen durch gegenläufige Wellen | 5.5 und 5.7 (5-34 bis 5-41; 5-58 bis 5-60) | Überarbeitung | Optionale Knoten/Bäuche nur bei vollständiger, gleichstarker Überlagerung; Zeigeraddition am ausgewählten Ort, bestehende Funktionen erhalten. |
| 06 | Reflexion am festen und losen Ende | 5.6 und 5.7 (5-42 bis 5-51) | Überarbeitung | Harmonische Konstruktion beibehalten, Einzel-/Doppelstörungen hinzufügen. Bestehende blaue/grüne Übergänge korrekt erhalten. |
| 07 | Reflexion an zwei Enden – Eigenschwingungen | 5.7 (5-52 bis 5-57, 5-64) | Vorhanden | Unveränderte freigegebene Fassung: Entdeckermodus, alle Randbedingungen, Nachleuchten, grüne normierte Amplitude 3; kein Kontrollmodus. |
| 08 | Schallwellen und Eigenschwingungen von Luftsäulen | 5.8 (5-65 bis 5-66) | Neu | Druck und Schnelle, longitudinale Teilchen, Kundt-Rohr mit ideal offenen/geschlossenen Enden, λ und f der Eigenmoden, effektive Länge gesondert. |
| 09 | Akustischer Dopplereffekt | 5.9 (5-67 bis 5-73) | Neu | Bewegte Quelle/Empfänger getrennt, Wellenfronten, empfangene Frequenz; ergänzend Schallmauer und Mach-Kegel geometrisch, keine extrapolierte Frequenzformel. |

## Abgrenzung zum Bestand

- 04 bis 06 sind nach der persönlichen Veröffentlichungsfreigabe als aktualisierte Fassungen integriert. Die bisherigen Browser-Adressen und QR-Codes bleiben als Weiterleitungen erreichbar; frühere Python-Downloads sowie ursprüngliche Repositories bleiben unverändert. 07 bleibt unverändert. Alle neun Karten sind in Unterrichtsreihenfolge eingeordnet, ohne Dubletten oder verlorene Links.
- Fourieranalyse und Fourier-Epizykel bleiben eigenständige vorhandene Vertiefungen im Kapitel mechanische Schwingungen. Der Mehrfachspalt ist ein separates Interferenzangebot. Keine Doppelentwicklung.
- Bestandsprüfung vom 23.12.2026: 28/28 HTTPS, 6/6 QR-Ziele, 58/60 Live-Browserprüfungen; zwei Fehler an den Einrastgrenzen der gleichlaufenden Wellen, sonst keine gravierenden festgestellten Funktionsfehler. Reflexionsübergang und Eigenmoden bestätigt.

## Vorgehen und Prüfkriterien

1. Python-Prototypen parallel, bevorzugt 01/02 und dann 03/08/09; 04–06 als gekennzeichnete Überarbeitungen. Entwicklungsdateien nach erfolgter Prüfung auf main bereitstellen.
2. Fachliche/numerische unabhängige Prüfungen sowie tatsächliche grafische Funktionsprüfungen, mehrere PC-Auflösungen, Anfangsbedingungen, Grenzfälle und Regressionen. Alle Ergebnisse dokumentieren.
3. Nach persönlicher Python-Freigabe eigenständig HTML umsetzen und Browservergleich durchführen. Offizielle Portal-/QR-/Handbuchintegration erst nach persönlicher Veröffentlichungsfreigabe.
4. Deutsches UI, Dezimalkomma, kursiv gesetzte Größen, aufrechte Einheiten, korrekt gesetzte Indizes, Scheitelwerte mit Dach, Zehnerpotenzen, Schieberegler und Direkteingaben (soweit sinnvoll), Start/Pause/Zurücksetzen/Wiedergabegeschwindigkeit, progressiver Kurvenaufbau mit sinnvoller Achsenskalierung.

## Veröffentlichungsstand 23.12.2026

MW01–06, 08 und 09 persönlich freigegeben und offiziell veröffentlicht. MW07 unverändert übernommen. Die acht freigegebenen HTML-Versionen bestanden zusammen 542/542 Offline-Browserprüfgruppen. Die vollständige Reihenfolge befindet sich im zentralen Portal.
