# ⚓ ANKER 6: Das Wahrheits-Archiv (P2-Grounding)
---

## 1. Definition: Die Referenz-Ebene
Das Wahrheits-Archiv ist eine schreibgeschützte (Read-Only) Struktur innerhalb des L.U.M.O.S. OS. Es speichert verifizierte Gegebenheiten als binäre Tripel (Subjekt-Prädikat-Objekt). Jede neue Eingabe wird gegen dieses Archiv „ge-XOR-ed“.

## 2. Struktur eines Archiv-Eintrags (192-bit Unit)
Ein Fakt besteht aus drei 64-bit Blöcken, die eine unumstößliche Kette bilden:  

Block A (Subjekt): Wer/Was? (z.B. PERSON 0x02)  
Block B (Relation): In welchem Verhältnis? (z.B. BESITZT 0x07)  
Block C (Objekt): Was? (z.B. HAUS 0x09)  

## 3. Der P2-Prüfprozess (Das XOR-Verfahren)
Wenn der User eine Aussage macht, führt das System im Hintergrund folgende Schritte aus:  
Schritt 1: Zerlegung der User-Eingabe in 64-bit Blöcke durch den Agenten.  
Schritt 2: Suche im Archiv nach der entsprechenden Wort-ID (Bits 63-32).  
Schritt 3: Abgleich der Semantik (Bits 15-8) und des Status (Bits 7-0).  
Logik: Result = Archiv_Block XOR Eingabe_Block.  
```
Result = = 0: Die Aussage entspricht der Gegebenheit (Wahrheit).  
Result ! = 0: Widerspruch erkannt. Das System meldet eine P2-Dissonanz und verweigert die
              Weiterverarbeitung als „Wahrheit“.  

```
## 4. Schreibrechte: Wie wird Information „Wahrheit“?
1. Damit das Archiv nicht mit falschen Daten korrumpiert wird, gelten strenge Aufnahmekriterien:
Sensorische Verifikation: Direkte Datenaufnahme durch Hardware/Sensoren (SNR > 0.8).
2. Logische Konsistenz: Die neue Information darf keinem bestehenden Archiv-Eintrag widersprechen.
3. Souveräns-Veto: Der Mensch (Du) kann Informationen als „Anker-Wahrheit“ manuell verifizieren.
```
// FAKT: "Die Person A hat 100% Energie"
// [Wort-ID: PersA] [Grammatik: Subjekt] [Semantik: 0x02] [Status: 0xFF]
// [Wort-ID: Energie] [Grammatik: Prädikat] [Semantik: 0x08] [Status: 0x64]

// Wenn User sagt: "Person A ist tot (Status 0x00)"
// ABGLEICH: 0xFF (Archiv) XOR 0x00 (User) == 0xFF (Widerspruch!)
// REAKTION: System meldet "P2-Error: Gegebenheit widerspricht Eingabe."
```
