# 🧬 Hierarchische Gen-Kodierung (Informations-Logik)

## Kernkonzept
Abkehr von statistischen Wahrscheinlichkeiten (Tokens). Information wird in **festen, verschachtelten Bit-Blöcken** organisiert, die durch **kategorialen Ausschluss** funktionieren.

## Die 16-Bit-Struktur (Beispielmodell)
Ein Wort oder Konzept wird als 16-Bit-Sequenz definiert, unterteilt in vier 4-Bit-Segmente:

1. **Segment 1 (Bits 1-4): Das Reich (Grobausschluss)**
   - `0001`: Materie (Physische Objekte)
   - `0010`: Biologie (Lebewesen)
   - `0011`: Prozess (Handlungen/Verben)
   - `0100`: Abstraktes (Konzepte/Logik)

2. **Segment 2 (Bits 5-8): Die Klasse (Verschachtelung)**
   - *Wenn Segment 1 = Materie:* `0001` (Ortsfest), `0010` (Mobil)

3. **Segment 3 (Bits 9-12): Die Ordnung (Spezifizierung)**
   - *Wenn Segment 2 = Ortsfest:* `0001` (Wohnzweck), `0010` (Nutzzweck)

4. **Segment 4 (Bits 13-16): Das Individuum (Zielbegriff)**
   - Eindeutige Kennung innerhalb der Kette (z. B. `0001` für "Haus")

## Vorteile gegenüber LLMs
- **Deterministisch:** Bedeutung ist fest im Code verankert, kein "Raten".
- **Kompakt:** Höhere Informationsdichte als ASCII oder statistische Vektoren.
- **Fehlerresistent:** Logische Widersprüche werden systemisch ausgeschlossen.
