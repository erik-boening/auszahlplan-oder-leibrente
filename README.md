# Auszahlplan oder Leibrente

Power-BI-Modell zur Auszahlungsphase des Altersvorsorgedepots ab 2027. Es vergleicht einen befristeten Auszahlplan mit einer lebenslangen Leibrente.

## Start

1. `Leibrente.pbip` in Power BI Desktop öffnen.
2. Falls die CSV-Datei an einem anderen Ort liegt: **Daten transformieren > Parameter bearbeiten** und bei `Quelldatei` den Pfad zu `Daten\12621-0001_de_flat.csv` eintragen.
3. **Aktualisieren** anklicken.
4. Die ausgeblendete Seite **Kontrolle** muss „Alle Kontrollwerte stimmen“ zeigen.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `Leibrente.Report` | Sieben LinkedIn-Seiten, dazu ausgeblendet Rechenmodell und Kontrolle |
| `Leibrente.SemanticModel` | Power-Query-Abfragen, Tabellen und Measures |
| `Daten` | Sterbetafel 2023/2025 (Destatis), DAV 2004 R |
| `Validierung` | Monatsgenaue Vergleichsrechnung in Python |
| `Formeln` | TeX-Quellen der Formelbilder |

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
