## 🏗️ REFERENZ: Grammatik-Rollen (16-bit)  
### Die Grammatik-ID (Bits 31-16) bestimmt die logische Funktion einer Informationseinheit innerhalb einer Gegebenheits-Struktur.  
- 0x0001 - SUBJEKT  
Definition: Der aktive Ausgangspunkt einer Handlung oder eines Zustands.  
Beispiel: [Die Person] handelt.  
- 0x0002 - OBJEKT_DIREKT  
Definition: Das unmittelbare Ziel oder der Empfänger einer Handlung.  
Beispiel: Die Person schützt [die Natur].  
- 0x0003 - OBJEKT_INDIREKT  
Definition: Der Nutznießer oder Leidtragende einer Handlung.  
Beispiel: Sie gibt [der Person] Energie.  
- 0x0004 - PRAEDIKAT  
Definition: Der Prozess, die Aktion oder der Zustand. Der logische Motor.  
Beispiel: Die Person [existiert].  
- 0x0005 - PRAEDIKAT_HILF  
Definition: Unterstützende Prozess-Marker (Modale Einordnung).  
Beispiele: Kann, soll, muss, darf.  
- 0x0006 - ADJEKTIV_ATTR  
Definition: Eine Eigenschaft, die fest mit einem Nomen verschmolzen ist.  
Beispiel: Der [grüne] Baum.  
- 0x0007 - ADJEKTIV_PRED  
Definition: Eine Eigenschaft, die über ein Prädikat zugewiesen wird.  
Beispiel: Der Baum ist [groß].  
- 0x0008 - ADVERB  
Definition: Beschreibt die näheren Umstände einer Handlung.  
Beispiel: Er entscheidet [ethisch].  
- 0x0009 - ARTIKEL_DEF  
Definition: Bestimmter Begleiter (weist auf bekannte Gegebenheit hin).  
Beispiele: Der, die, das.  
- 0x000A - ARTIKEL_INDEF  
Definition: Unbestimmter Begleiter (weist auf neue/beliebige Gegebenheit hin).  
Beispiele: Ein, eine.  
- 0x000B - PRAEPOSITION  
Definition: Setzt Entitäten in räumliche oder logische Verhältnisse.  
Beispiele: In, auf, für, gegen, trotz.  
- 0x000C - KONJUNKTION_KOOR  
Definition: Gleichwertige Verbindung von Informationseinheiten.  
Beispiele: Und, oder.  
- 0x000D - KONJUNKTION_SUB  
Definition: Unterordnende Verbindung (Beginn von Logik-Ketten).  
Beispiele: Weil, wenn, obwohl.  
- 0x000E - NOMEN_SUBJEKT  
Definition: Ein Name/Ding in der Rolle des Handelnden.  
Beispiel: [Das Haus] steht.  
- 0x000F - NOMEN_OBJEKT  
Definition: Ein Name/Ding in der Rolle des Zielobjekts.  
Beispiel: Ich sehe [das Haus].  
- 0x0010 - NOMEN_GENITIV  
Definition: Zeigt Zugehörigkeit oder Herkunft an.  
Beispiel: Das Dach [des Hauses].  
- 0x0011 - PRONOMEN_PERS  
Definition: Stellvertreter für eine bereits definierte Person-ID.  
Beispiele: Ich, du, er, sie, es.  
- 0x0012 - PRONOMEN_POSS  
Definition: Zeigt Besitzverhältnisse an.  
Beispiele: Mein, dein, sein.  
- 0x0013 - PRONOMEN_REL  
Definition: Rückbezug auf eine vorherige Informationseinheit.  
Beispiele: Welcher, der, die.  
- 0x0014 - ZAHL  
Definition: Quantifizierung von Mengen (0x08).  
Beispiele: Eins, viele, 1024.  
- 0x0015 - EIGENNAME  
Definition: Einmaliger Identifikator für eine spezifische Entität.  
Beispiele: L.U.M.O.S., Berlin.  
- 0x0016 - INTERJEKTION  
Definition: Ausrufe oder isolierte Zustandsmarker.  
Beispiele: Oh, Achtung, Ja, Nein.  
- 0x0000 - UNBEKANNT  
Definition: Fehlerwert oder undefinierte Grammatik-Rolle.  
