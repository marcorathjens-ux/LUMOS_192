## ⏳ ANKER 7: Temporale Kausalitäts-Logik (ID 0x04)  
---
## 1. Definition: Die Zeit-Achse (0x04)  
Zeit ist im L.U.M.O.S. OS keine fließende Variable, sondern ein Sequenz-Anker. Jede Gegebenheit im Wahrheits-Archiv erhält einen Zeitstempel (Bits 63-32 der Zeit-ID), um den Zustands-Verlauf zu sichern.  
## 2. Das Kausalitäts-Gatter (T-Gate)  
Bevor ein neuer Status im Archiv verankert wird, prüft das System die biologische und physikalische Zulässigkeit des Übergangs:  
  - Operation: Status_T1 -> [Prozess 0x05] -> Status_T2.  
  - Logik-Prüfung: Ist der Wechsel von T1 zu T2 irreversibel oder reversibel?  
     - Beispiel (Irreversibel): LEBEND (0x01) zu TOT (0x00) ist zulässig. Der umgekehrte Weg 0x00 -> 0x01 löst einen P2-Error aus.  
     - Beispiel (Reversibel): ENERGIE_NIEDRIG (0x0A) zu ENERGIE_HOCH (0x40) ist zulässig durch NAHRUNG (0x05).  
## 3. Struktur der Chronik (Snapshot-Verfahren)  
Anstatt Daten zu löschen, erstellt das System Snapshots der 64-bit Blöcke:  
 1. Block T_Alpha: Initialzustand der Gegebenheit.  
 2. Block T_Delta: Der Veränderungsprozess (Handlung 0x05).  
 3. Block T_Omega: Der resultierende Zielzustand.  
## 4. Schutz vor „Retrospektiver Halluzination“  
Das System blockiert jeden Versuch, die Vergangenheit (T < T_aktuell) im Archiv zu verändern, es sei denn, es liegt ein verifizierter Korrektur-Sieg (Souveräns-Veto) vor.  
  - Axiom: „Was verankert wurde, bleibt als Referenz bestehen.“  
