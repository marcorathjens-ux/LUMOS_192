"""
Symbiotic Methodology - 32-bit Word Mapper
==========================================
Struktur einer 32-bit Einheit:
  [Bits 31-16] = Wort-ID       (0x0000 - 0xFFFF = ~65k eindeutige Wörter)
  [Bits 15-0 ] = Grammatik-ID  (0x0000 - 0xFFFF = grammatikalische Rolle)

Beispiel:
  0x00140001 = Wort "ich" (0x0014) + Rolle "PRONOMEN_PERS" (0x0011)

Bidirektional, dynamisch erweiterbar, persistent.
"""

import json
import os
import re

WORD_FILE    = "word_map.json"

# ============================================================
#  RESERVIERTE STEUERZEICHEN (obere 16-bit)
# ============================================================
RESERVED_WORDS = {
    0x0000: "<UNBEKANNT>",
    0x0001: "<SATZANFANG>",
    0x0002: "<SATZENDE>",
    0x0003: "<KOMMA>",
    0x0004: "<FRAGEZEICHEN>",
    0x0005: "<AUSRUFEZEICHEN>",
    0x0006: "<PAUSE>",
    0x0007: "<ABSATZ>",
}

# ============================================================
#  GRAMMATIKALISCHE ROLLEN (untere 16-bit)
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
        self.word_file     = word_file
        self.word_to_id    = {}
        self.id_to_word    = {}
        self.next_word_id  = len(RESERVED_WORDS)
        self.role_to_id    = {v: k for k, v in GRAMMAR_ROLES.items()}

        for code, sym in RESERVED_WORDS.items():
            self.id_to_word[code] = sym

        if os.path.exists(word_file):
            self._load()
        else:
            self._init_base()
            self._save()

    # ----------------------------------------------------------
    #  KERN
    # ----------------------------------------------------------

    def encode_word(self, word, auto_add=True):
        key = word.lower() if not (word and word[0].isupper()) else word
        if key in self.word_to_id:
            return self.word_to_id[key]
        if auto_add:
            return self._assign(word)
        return 0x0000

    def encode_role(self, role_name):
        return self.role_to_id.get(role_name.upper(), 0x0000)

    def encode_32(self, word, role="UNBEKANNT", auto_add=True):
        """Wort + Rolle → 32-bit"""
        word_id    = self.encode_word(word, auto_add)
        grammar_id = self.encode_role(role)
        return (word_id << 16) | grammar_id

    def decode_32(self, value_32):
        """32-bit → (Wort, Rolle)"""
        word_id    = (value_32 >> 16) & 0xFFFF
        grammar_id =  value_32        & 0xFFFF
        word = self.id_to_word.get(word_id, "<UNBEKANNT>")
        role = GRAMMAR_ROLES.get(grammar_id, "UNBEKANNT")
        return word, role

    def encode_sentence(self, sentence, auto_add=True):
        """Satz → Liste von 32-bit Werten"""
        result = [(0x0001 << 16) | 0x0000]
        tokens = re.findall(r'\w+|[.,!?;]', sentence)
        for token in tokens:
            if token == ',':
                result.append((0x0003 << 16) | 0x0000)
            elif token == '?':
                result.append((0x0004 << 16) | 0x0000)
            elif token == '!':
                result.append((0x0005 << 16) | 0x0000)
            elif token == '.':
                result.append((0x0002 << 16) | 0x0000)
            else:
                role = self._detect_role(token)
                result.append(self.encode_32(token, role, auto_add))
        result.append((0x0002 << 16) | 0x0000)
        return result

    def format_32(self, value_32):
        word, role = self.decode_32(value_32)
        word_id    = (value_32 >> 16) & 0xFFFF
        grammar_id =  value_32        & 0xFFFF
        return (f"0x{value_32:08X}  |  "
                f"Wort: '{word}' (0x{word_id:04X})  |  "
                f"Rolle: {role} (0x{grammar_id:04X})")

    # ----------------------------------------------------------
    #  ROLLENERKENNUNG (regelbasiert, Basis)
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
                 "jetzt", "dann", "so"]:
            return "ADVERB"
        if token[0].isupper():
            return "NOMEN_SUBJEKT"
        if t.endswith(("en", "ist", "bin", "hat", "wird", "war")):
            return "PRAEDIKAT"
        return "UNBEKANNT"

    # ----------------------------------------------------------
    #  PERSISTENZ
    # ----------------------------------------------------------

    def _assign(self, word):
        if self.next_word_id > 0xFFFF:
            raise OverflowError("Word-ID Kapazität (65535) erreicht!")
        code = self.next_word_id
        key  = word.lower() if not (word and word[0].isupper()) else word
        self.word_to_id[key]  = code
        self.id_to_word[code] = word
        self.next_word_id += 1
        self._save()
        print(f"  + '{word}' → 0x{code:04X}")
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
        used  = len(self.word_to_id)
        avail = 0xFFFF - len(RESERVED_WORDS) - used
        print(f"\n{'='*60}")
        print(f"  32-bit Mapper  |  Wörter: {used:,}  |  Verfügbar: {avail:,}")
        print(f"  Grammatikrollen: {len(GRAMMAR_ROLES)}  |  "
              f"Max. Kapazität: {0xFFFF - len(RESERVED_WORDS):,}")
        print(f"{'='*60}\n")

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
    print("\n" + "="*60)
    print("  Symbiotic Methodology - 32-bit Word Mapper")
    print("="*60 + "\n")

    mapper = WordMapper()
    mapper.stats()

    print("--- 32-bit Kodierung ---")
    tests = [
        ("ich",          "PRONOMEN_PERS"),
        ("denke",        "PRAEDIKAT"),
        ("also",         "ADVERB"),
        ("Architektur",  "NOMEN_SUBJEKT"),
        ("Exokortex",    "EIGENNAME"),
    ]
    for word, role in tests:
        v = mapper.encode_32(word, role)
        print(f"  {mapper.format_32(v)}")

    print("\n--- Satz kodieren ---")
    satz = "ich denke also bin ich"
    values = mapper.encode_sentence(satz)
    print(f"  Original: '{satz}'")
    for v in values:
        word, role = mapper.decode_32(v)
        if word not in ("<SATZANFANG>", "<SATZENDE>"):
            print(f"    {mapper.format_32(v)}")

    print("\n--- Projektspezifische Wörter ---")
    projekt = ["Exokortex", "Wertgewichtung", "Tokenisierung",
               "Symbiose", "Ethikfundament", "Bewusstsein"]
    for w in projekt:
        v = mapper.encode_32(w, "EIGENNAME")
        print(f"  {mapper.format_32(v)}")

    mapper.stats()
