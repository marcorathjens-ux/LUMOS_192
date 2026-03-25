"""
OS-LUMOS | Symbiotic Methodology - 64-bit Word Mapper
======================================================
Struktur einer 64-bit Einheit:

  [Bits 63-32] = Wort-ID        (32-bit → ~4,3 Mrd. Wörter, alle Sprachen)
  [Bits 31-16] = Grammatik-ID   (16-bit → 65.535 grammatikalische Rollen)
  [Bits 15-8 ] = Semantik-ID    (8-bit  → 256 semantische Kategorien)
  [Bits 7-0  ] = RESERVIERT     (8-bit  → Hardware/SNR-Architektur, frei)

Beispiel:
  0x0000001400110200 =
    Wort: 'ich'     (0x00000014)
    Rolle: PRONOMEN_PERS (0x0011)
    Semantik: PERSON (0x02)
    Reserviert: 0x00

Oktal-kompatibel | Post-Binary RGB-Octal Logic
Morphological Reservoir Computer ready
Bidirektional | Dynamisch | Persistent
"""

import json
import os
import re

WORD_FILE = "word_map.json"

# ============================================================
#  RESERVIERTE STEUERZEICHEN (Wort-Ebene, Bits 63-32)
# ============================================================
RESERVED_WORDS = {
    0x00000000: "<UNBEKANNT>",
    0x00000001: "<SATZANFANG>",
    0x00000002: "<SATZENDE>",
    0x00000003: "<KOMMA>",
    0x00000004: "<FRAGEZEICHEN>",
    0x00000005: "<AUSRUFEZEICHEN>",
    0x00000006: "<PAUSE>",
    0x00000007: "<ABSATZ>",
}

# ============================================================
#  GRAMMATIKALISCHE ROLLEN (Bits 31-16)
# ============================================================
GRAMMAR_ROLES = {
    0x0000: "UNBEKANNT",
    0x0001: "SUBJEKT",
    0x0002: "OBJEKT_DIREKT",
    0x0003: "OBJEKT_INDIREKT",
    0x0004: "PRAEDIKAT",
    0x0005: "PRAEDIKAT_HILF",
    0x0006: "ADJEKTIV_ATTR",
    0x0007: "ADJEKTIV_PRED",
    0x0008: "ADVERB",
    0x0009: "ARTIKEL_DEF",
    0x000A: "ARTIKEL_INDEF",
    0x000B: "PRAEPOSITION",
    0x000C: "KONJUNKTION_KOOR",
    0x000D: "KONJUNKTION_SUB",
    0x000E: "NOMEN_SUBJEKT",
    0x000F: "NOMEN_OBJEKT",
    0x0010: "NOMEN_GENITIV",
    0x0011: "PRONOMEN_PERS",
    0x0012: "PRONOMEN_POSS",
    0x0013: "PRONOMEN_REL",
    0x0014: "ZAHL",
    0x0015: "EIGENNAME",
    0x0016: "INTERJEKTION",
}

# ============================================================
#  SEMANTISCHE KATEGORIEN (Bits 15-8)
# ============================================================
SEMANTIC_CATEGORIES = {
    0x00: "UNBEKANNT",
    0x01: "ABSTRAKT",        # Idee, Gedanke, Konzept
    0x02: "PERSON",          # Mensch, Name, Pronomen
    0x03: "ORT",             # Stadt, Land, Raum
    0x04: "ZEIT",            # Tag, Jahr, Moment
    0x05: "HANDLUNG",        # Verb, Prozess, Aktion
    0x06: "EIGENSCHAFT",     # Adjektiv, Merkmal
    0x07: "BEZIEHUNG",       # Präposition, Konjunktion
    0x08: "MENGE",           # Zahl, Maß, Gewicht
    0x09: "TECHNIK",         # System, Code, Maschine
    0x0A: "NATUR",           # Tier, Pflanze, Element
    0x0B: "EMOTION",         # Gefühl, Stimmung
    0x0C: "KOMMUNIKATION",   # Sprache, Signal, Wort
    0x0D: "LOGIK",           # Wenn, Dann, Also
    0x0E: "ETHIK",           # Wert, Moral, Recht
    0x0F: "WISSENSCHAFT",    # Forschung, Theorie
    # 0x10 - 0xFF frei für Erweiterung
}

# ============================================================
#  BASIS-WORTSCHATZ DEUTSCH
# ============================================================
BASE_VOCABULARY = [
    "der", "die", "das", "ein", "eine", "einen", "einem", "einer", "eines",
    "den", "dem", "des",
    "ich", "du", "er", "sie", "es", "wir", "ihr",
    "mich", "dich", "sich", "uns", "euch",
    "mir", "dir", "ihm", "ihnen",
    "mein", "dein", "sein", "unser", "euer",
    "haben", "werden", "können", "müssen", "sollen", "wollen", "dürfen",
    "machen", "gehen", "kommen", "sehen", "geben", "nehmen", "wissen", "denken",
    "sagen", "fragen", "antworten", "arbeiten", "leben", "bleiben", "heißen",
    "stehen", "liegen", "lassen", "halten", "zeigen", "spielen", "laufen",
    "ist", "bin", "bist", "sind", "seid", "war", "waren", "wird", "wurden",
    "hat", "habe", "hast", "hatte", "hatten",
    "gut", "schlecht", "groß", "klein", "neu", "alt", "jung", "lang", "kurz",
    "hoch", "tief", "schnell", "langsam", "stark", "schwach", "hell", "dunkel",
    "wichtig", "richtig", "falsch", "möglich", "nötig", "einfach", "schwer",
    "nicht", "auch", "noch", "schon", "nur", "sehr", "immer", "nie", "oft",
    "hier", "dort", "heute", "gestern", "morgen", "jetzt", "dann", "so",
    "ja", "nein", "vielleicht", "warum", "wie", "wo", "wann", "was", "wer",
    "in", "an", "auf", "unter", "über", "vor", "hinter", "neben", "zwischen",
    "mit", "ohne", "für", "gegen", "durch", "um", "bei", "nach", "von", "zu",
    "aus", "seit", "bis", "während", "wegen",
    "und", "oder", "aber", "denn", "weil", "dass", "wenn", "als", "ob",
    "obwohl", "damit", "sodass", "bevor", "nachdem",
    "null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben",
    "acht", "neun", "zehn", "hundert", "tausend",
    "Mensch", "Zeit", "Jahr", "Tag", "Weg", "Mann", "Frau", "Kind", "Hand",
    "Auge", "Stadt", "Land", "Welt", "Haus", "Arbeit", "Leben", "Wort",
    "Frage", "Antwort", "Problem", "Lösung", "System", "Teil", "Ende", "Anfang",
    "Gedanke", "Idee", "Möglichkeit", "Bedeutung", "Wert", "Ziel",
    "hallo", "tschüss", "bitte", "danke",
]


class WordMapper:
    def __init__(self, word_file=WORD_FILE):
        self.word_file    = word_file
        self.word_to_id   = {}
        self.id_to_word   = {}
        self.next_word_id = len(RESERVED_WORDS)

        self.role_to_id   = {v: k for k, v in GRAMMAR_ROLES.items()}
        self.sem_to_id    = {v: k for k, v in SEMANTIC_CATEGORIES.items()}

        for code, sym in RESERVED_WORDS.items():
            self.id_to_word[code] = sym

        if os.path.exists(word_file):
            self._load()
        else:
            self._init_base()
            self._save()

    # ----------------------------------------------------------
    #  KERN - ENKODIERUNG
    # ----------------------------------------------------------

    def encode_word(self, word, auto_add=True):
        """Wort → 32-bit Wort-ID"""
        key = word.lower() if not (word and word[0].isupper()) else word
        if key in self.word_to_id:
            return self.word_to_id[key]
        if auto_add:
            return self._assign(word)
        return 0x00000000

    def encode_role(self, role_name):
        """Grammatikrolle → 16-bit ID"""
        return self.role_to_id.get(role_name.upper(), 0x0000)

    def encode_semantic(self, category_name):
        """Semantische Kategorie → 8-bit ID"""
        return self.sem_to_id.get(category_name.upper(), 0x00)

    def encode_64(self, word, role="UNBEKANNT", semantic="UNBEKANNT", auto_add=True):
        """
        Wort + Rolle + Semantik → 64-bit Wert
        [Bits 63-32] = Wort-ID
        [Bits 31-16] = Grammatik-ID
        [Bits 15-8 ] = Semantik-ID
        [Bits 7-0  ] = 0x00 (reserviert)
        """
        word_id    = self.encode_word(word, auto_add)
        grammar_id = self.encode_role(role)
        sem_id     = self.encode_semantic(semantic)
        return (word_id << 32) | (grammar_id << 16) | (sem_id << 8) | 0x00

    def decode_64(self, value_64):
        """64-bit Wert → (Wort, Rolle, Semantik, Reserviert)"""
        word_id    = (value_64 >> 32) & 0xFFFFFFFF
        grammar_id = (value_64 >> 16) & 0xFFFF
        sem_id     = (value_64 >>  8) & 0xFF
        reserved   =  value_64        & 0xFF
        word     = self.id_to_word.get(word_id, "<UNBEKANNT>")
        role     = GRAMMAR_ROLES.get(grammar_id, "UNBEKANNT")
        semantic = SEMANTIC_CATEGORIES.get(sem_id, "UNBEKANNT")
        return word, role, semantic, reserved

    def encode_sentence(self, sentence, auto_add=True):
        """Satz → Liste von 64-bit Werten"""
        result = [(0x00000001 << 32) | 0x00000000]  # SATZANFANG

        tokens = re.findall(r'\w+|[.,!?;]', sentence)
        for token in tokens:
            if token == ',':
                result.append((0x00000003 << 32))
            elif token == '?':
                result.append((0x00000004 << 32))
            elif token == '!':
                result.append((0x00000005 << 32))
            elif token == '.':
                result.append((0x00000002 << 32))
            else:
                role     = self._detect_role(token)
                semantic = self._detect_semantic(token, role)
                result.append(self.encode_64(token, role, semantic, auto_add))

        result.append((0x00000002 << 32))  # SATZENDE
        return result

    def format_64(self, value_64):
        """64-bit Wert als lesbarer String"""
        word, role, semantic, reserved = self.decode_64(value_64)
        word_id    = (value_64 >> 32) & 0xFFFFFFFF
        grammar_id = (value_64 >> 16) & 0xFFFF
        sem_id     = (value_64 >>  8) & 0xFF
        return (
            f"0x{value_64:016X}\n"
            f"    Wort:     '{word}' (0x{word_id:08X})\n"
            f"    Rolle:    {role} (0x{grammar_id:04X})\n"
            f"    Semantik: {semantic} (0x{sem_id:02X})\n"
            f"    Reserv.:  0x{reserved:02X} [SNR/Hardware frei]\n"
        )

    # ----------------------------------------------------------
    #  AUTOMATISCHE ERKENNUNG (regelbasiert, Basis)
    # ----------------------------------------------------------

    def _detect_role(self, token):
        t = token.lower()
        if t in ["der", "die", "das", "den", "dem", "des"]:
            return "ARTIKEL_DEF"
        if t in ["ein", "eine", "einen", "einem", "einer", "eines"]:
            return "ARTIKEL_INDEF"
        if t in ["ich", "du", "er", "sie", "es", "wir", "ihr"]:
            return "PRONOMEN_PERS"
        if t in ["mein", "dein", "sein", "ihr", "unser", "euer"]:
            return "PRONOMEN_POSS"
        if t in ["und", "oder", "aber", "denn"]:
            return "KONJUNKTION_KOOR"
        if t in ["weil", "dass", "wenn", "als", "ob", "obwohl", "damit"]:
            return "KONJUNKTION_SUB"
        if t in ["in", "an", "auf", "unter", "über", "vor", "hinter",
                 "neben", "mit", "ohne", "für", "durch", "um", "bei",
                 "nach", "von", "zu", "aus", "seit", "bis"]:
            return "PRAEPOSITION"
        if t in ["nicht", "auch", "noch", "schon", "nur", "sehr",
                 "immer", "nie", "oft", "hier", "dort", "heute",
                 "jetzt", "dann", "so", "also"]:
            return "ADVERB"
        if token[0].isupper():
            return "NOMEN_SUBJEKT"
        if t.endswith(("en", "ist", "bin", "hat", "wird", "war")):
            return "PRAEDIKAT"
        return "UNBEKANNT"

    def _detect_semantic(self, token, role):
        """Semantische Kategorie aus Wort + Rolle ableiten"""
        t = token.lower()
        if role in ["PRONOMEN_PERS", "PRONOMEN_POSS"]:
            return "PERSON"
        if role in ["ARTIKEL_DEF", "ARTIKEL_INDEF",
                    "PRAEPOSITION", "KONJUNKTION_KOOR",
                    "KONJUNKTION_SUB"]:
            return "BEZIEHUNG"
        if role == "ADVERB":
            if t in ["heute", "gestern", "morgen", "jetzt", "dann", "immer", "nie", "oft"]:
                return "ZEIT"
            if t in ["hier", "dort", "wo"]:
                return "ORT"
            return "LOGIK"
        if role in ["PRAEDIKAT", "PRAEDIKAT_HILF"]:
            return "HANDLUNG"
        if role in ["ADJEKTIV_ATTR", "ADJEKTIV_PRED"]:
            return "EIGENSCHAFT"
        if role == "ZAHL":
            return "MENGE"
        if role in ["NOMEN_SUBJEKT", "NOMEN_OBJEKT"]:
            if t in ["mensch", "mann", "frau", "kind", "person"]:
                return "PERSON"
            if t in ["stadt", "land", "haus", "weg", "ort"]:
                return "ORT"
            if t in ["zeit", "tag", "jahr", "moment"]:
                return "ZEIT"
            if t in ["system", "code", "maschine", "computer"]:
                return "TECHNIK"
            if t in ["idee", "gedanke", "konzept", "bedeutung"]:
                return "ABSTRAKT"
            if t in ["wert", "ethik", "moral", "recht"]:
                return "ETHIK"
            if t in ["wort", "sprache", "frage", "antwort"]:
                return "KOMMUNIKATION"
        return "UNBEKANNT"

    # ----------------------------------------------------------
    #  PERSISTENZ
    # ----------------------------------------------------------

    def _assign(self, word):
        if self.next_word_id > 0xFFFFFFFF:
            raise OverflowError("32-bit Wort-ID Kapazität erreicht!")
        code = self.next_word_id
        key  = word.lower() if not (word and word[0].isupper()) else word
        self.word_to_id[key]  = code
        self.id_to_word[code] = word
        self.next_word_id += 1
        self._save()
        print(f"  + '{word}' → 0x{code:08X}")
        return code

    def _init_base(self):
        print(f"Initialisiere Basis-Wortschatz ({len(BASE_VOCABULARY)} Wörter)...")
        for word in BASE_VOCABULARY:
            key = word.lower() if not (word and word[0].isupper()) else word
            if key not in self.word_to_id:
                code = self.next_word_id
                self.word_to_id[key]  = code
                self.id_to_word[code] = word
                self.next_word_id += 1

    def stats(self):
        used = len(self.word_to_id)
        print(f"\n{'='*65}")
        print(f"  OS-LUMOS | 64-bit Word Mapper")
        print(f"  Wörter:          {used:,}")
        print(f"  Max. Kapazität:  {0xFFFFFFFF:,} (32-bit Wort-ID)")
        print(f"  Grammatikrollen: {len(GRAMMAR_ROLES)}")
        print(f"  Semantik-Kat.:   {len(SEMANTIC_CATEGORIES)}")
        print(f"  Reserviert:      8-bit frei für SNR/Hardware")
        print(f"{'='*65}\n")

    def _save(self):
        with open(self.word_file, 'w', encoding='utf-8') as f:
            json.dump({"next_id": self.next_word_id,
                       "word_to_id": self.word_to_id},
                      f, ensure_ascii=False, indent=2)

    def _load(self):
        with open(self.word_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.next_word_id = data["next_id"]
        self.word_to_id   = data["word_to_id"]
        self.id_to_word   = {int(v): k for k, v in self.word_to_id.items()}
        for code, sym in RESERVED_WORDS.items():
            self.id_to_word[code] = sym
        print(f"Mapper geladen: {len(self.word_to_id):,} Wörter")


# ============================================================
#  DEMO
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*65)
    print("  OS-LUMOS | Symbiotic Methodology - 64-bit Word Mapper")
    print("="*65 + "\n")

    mapper = WordMapper()
    mapper.stats()

    # Beispiel 1: Einzelne 64-bit Kodierung
    print("--- 64-bit Kodierung ---\n")
    tests = [
        ("ich",            "PRONOMEN_PERS",  "PERSON"),
        ("denke",          "PRAEDIKAT",      "HANDLUNG"),
        ("Architektur",    "NOMEN_SUBJEKT",  "ABSTRAKT"),
        ("Exokortex",      "EIGENNAME",      "TECHNIK"),
        ("Ethikfundament", "EIGENNAME",      "ETHIK"),
    ]
    for word, role, sem in tests:
        v = mapper.encode_64(word, role, sem)
        print(mapper.format_64(v))

    # Beispiel 2: Satz
    print("--- Satz kodieren ---\n")
    satz = "ich denke also bin ich"
    values = mapper.encode_sentence(satz)
    print(f"  Original: '{satz}'\n")
    for v in values:
        word, role, sem, _ = mapper.decode_64(v)
        if word not in ("<SATZANFANG>", "<SATZENDE>"):
            print(mapper.format_64(v))

    mapper.stats()
