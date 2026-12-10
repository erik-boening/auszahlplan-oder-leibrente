# Auszahlplan oder Leibrente

Power-BI-Modell zur Auszahlungsphase des Altersvorsorgedepots ab 2027. Es vergleicht einen befristeten Auszahlplan mit einer lebenslangen Leibrente.

## Vorschau

<p align="center">
<a href="Vorschau.pdf"><img src="Bilder/vorschau.gif" width="420" alt="Die sieben Seiten der Analyse nacheinander"></a>
<br>
<sub>Die sieben Seiten nacheinander. Ein Klick öffnet das PDF.</sub>
</p>

<details>
<summary><b>Alle Seiten einzeln ansehen</b></summary>
<br>
<p align="center">
<a href="Bilder/seite-1.png"><img src="Bilder/seite-1.png" width="260" alt="Seite 1: Langlebigkeit als Risiko der Auszahlungsphase"></a>
<a href="Bilder/seite-2.png"><img src="Bilder/seite-2.png" width="260" alt="Seite 2: Zeitlicher Verlauf der monatlichen Leistungen"></a>
<a href="Bilder/seite-3.png"><img src="Bilder/seite-3.png" width="260" alt="Seite 3: Vergleich der kumulierten Auszahlungen"></a>
<a href="Bilder/seite-4.png"><img src="Bilder/seite-4.png" width="260" alt="Seite 4: Erwartete Barwerte: zu Lebzeiten und als Nachlass"></a>
<a href="Bilder/seite-5.png"><img src="Bilder/seite-5.png" width="260" alt="Seite 5: Sensitivität gegenüber den Renditeannahmen"></a>
<a href="Bilder/seite-6.png"><img src="Bilder/seite-6.png" width="260" alt="Seite 6: Zielkonflikte der Auszahlungsformen"></a>
<a href="Bilder/seite-7.png"><img src="Bilder/seite-7.png" width="260" alt="Seite 7: Datengrundlage, Modellierung und Validierung"></a>
</p>
</details>

## Start

1. `Leibrente.pbip` in Power BI Desktop öffnen.
2. Falls die CSV-Datei an einem anderen Ort liegt: **Daten transformieren > Parameter bearbeiten** und bei `Quelldatei` den Pfad zu `Daten\12621-0001_de_flat.csv` eintragen.
3. **Aktualisieren** anklicken.
4. Die ausgeblendete Seite **Kontrolle** muss „Alle Kontrollwerte stimmen“ zeigen.

## Aufbau

| Pfad | Inhalt |
|---|---|
| `Leibrente.Report` | Sieben LinkedIn-Seiten, dazu ausgeblendet Rechenmodell und Kontrolle |
| `Leibrente.SemanticModel` | Power-Query-Abfragen, Tabellen und Measures |
| `Daten` | Sterbetafel 2023/2025 (Destatis), DAV 2004 R |
| `Validierung` | Monatsgenaue Vergleichsrechnung in Python |
| `Formeln` | TeX-Quellen der Formelbilder |
| `Bilder`, `Vorschau.pdf` | Die sieben Seiten als Bilder und als PDF |

## Modell

- **Sterblichkeit:** Bevölkerung (Periodentafel, ab 101 logistisch fortgeschrieben), DAV 2004 R 1. Ordnung (Tarif) oder 2. Ordnung (Versicherte). Optional mit jährlichem Sterblichkeitsrückgang.
- **Leibrente:** monatlich vorschüssig, unisex 50:50, Rechnungszins 1,0 %, Rentenkosten 1,5 %. Zinsüberschüsse erhöhen die Rente jährlich.
- **Auszahlplan:** Rate alle drei Jahre neu festgelegt, konstante Rendite oder Einbruch von 30 % zu Beginn oder spät bei gleicher Durchschnittsrendite.
- **Break-even-Alter:** Alter, ab dem die Rentensumme dauerhaft mindestens so hoch ist wie die Plansumme. Nominal, ohne Zinseffekt und ohne vererbbares Depot.
- **Erwartete Barwerte:** Leistungen zu Lebzeiten und Nachlass, gewichtet mit Überleben und Diskontzins.

## Grenzen

Nicht enthalten sind Steuern, Risiko- und Kostenüberschüsse, zufällige Renditeverläufe und die gesetzliche Mischform aus 80 % Leibrente und 20 % weiterer Anlage. Bei der DAV 2004 R 2. Ordnung ist der Übergang vom Start- zum Zieltrend mit 10 und 15 Jahren angesetzt. Keine Anlageberatung.

## Quellen

- AltZertG § 1 Abs. 1 in der Fassung ab 2027 (BGBl. 2026 I Nr. 156)
- Statistisches Bundesamt, GENESIS-Tabelle 12621-0001, Datenlizenz Deutschland – Namensnennung – Version 2.0
- Deutsche Aktuarvereinigung, Sterbetafel DAV 2004 R, Aggregattafel
- Stiftung Warentest Finanzen 12/2026, Sofortrenten
