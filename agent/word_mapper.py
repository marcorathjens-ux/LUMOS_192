"""
Symbiotic Methodology - 16-bit Word Mapper
==========================================
Deutscher Wortschatz → feste 16-bit Werte (0x0000 - 0xFFFF)
Bidirektional: Wort → 16-bit und 16-bit → Wort
Dynamisch erweiterbar + persistente Speicherung
"""

import json
import os
import struct

# Dateipfad für persistente Speicherung
MAPPER_FILE = "word_map.json"

# Reservierte Werte (Steuerzeichen)
RESERVED = {
    0x0000: "<UNBEKANNT>",
    0x0001: "<SATZANFANG>",
    0x0002: "<SATZENDE>",
    0x0003: "<KOMMA>",
    0x0004: "<FRAGE>",
    0x0005: "<AUSRUF>",
    0x0006: "<PAUSE>",
    0x0007: "<ABSATZ>",
}

# Basis-Wortschatz Deutsch (Kern-Vokabular)
BASE_VOCABULARY = [
    # Artikel
    "der", "die", "das", "ein", "eine", "einen", "einem", "einer", "eines",
    "den", "dem", "des",
    # Pronomen
    "ich", "du", "er", "sie", "es", "wir", "ihr", "sie", "Sie",
    "mich", "dich", "sich", "uns", "euch",
    "mir", "dir", "ihm", "ihr", "uns", "euch", "ihnen",
    "mein", "dein", "sein", "ihr", "unser", "euer",
    # Verben (Grundform)
    "sein", "haben", "werden", "können", "müssen", "sollen", "wollen", "dürfen",
    "machen", "gehen", "kommen", "sehen", "geben", "nehmen", "wissen", "denken",
    "sagen", "fragen", "antworten", "arbeiten", "leben", "bleiben", "heißen",
    "stehen", "liegen", "lassen", "halten", "zeigen", "spielen", "laufen",
    "ist", "bin", "bist", "sind", "seid", "war", "waren", "wird", "wurden",
    "hat", "habe", "hast", "haben", "hatte", "hatten",
    # Adjektive
    "gut", "schlecht", "groß", "klein", "neu", "alt", "jung", "lang", "kurz",
    "hoch", "tief", "schnell", "langsam", "stark", "schwach", "hell", "dunkel",
    "wichtig", "richtig", "falsch", "möglich", "nötig", "einfach", "schwer",
    # Adverbien
    "nicht", "auch", "noch", "schon", "nur", "sehr", "immer", "nie", "oft",
    "hier", "dort", "heute", "gestern", "morgen", "jetzt", "dann", "so",
    "ja", "nein", "vielleicht", "warum", "wie", "wo", "wann", "was", "wer",
    # Präpositionen
    "in", "an", "auf", "unter", "über", "vor", "hinter", "neben", "zwischen",
    "mit", "ohne", "für", "gegen", "durch", "um", "bei", "nach", "von", "zu",
    "aus", "seit", "bis", "während", "wegen",
    # Konjunktionen
    "und", "oder", "aber", "denn", "weil", "dass", "wenn", "als", "ob",
    "obwohl", "damit", "sodass", "bevor", "nachdem", "während",
    # Zahlen
    "null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben",
    "acht", "neun", "zehn", "hundert", "tausend",
    # Häufige Nomen
    "Mensch", "Zeit", "Jahr", "Tag", "Weg", "Mann", "Frau", "Kind", "Hand",
    "Auge", "Stadt", "Land", "Welt", "Haus", "Arbeit", "Leben", "Wort",
    "Frage", "Antwort", "Problem", "Lösung", "System", "Teil", "Ende", "Anfang",
    "Gedanke", "Idee", "Möglichkeit", "Bedeutung", "Wert", "Ziel", "Weg",
]


class WordMapper:
    def __init__(self, filepath=MAPPER_FILE):
        self.filepath = filepath
        self.word_to_int = {}   # Wort → 16-bit Integer
        self.int_to_word = {}   # 16-bit Integer → Wort
        self.next_id = len(RESERVED)  # Start nach reservierten Werten

        # Reservierte Steuerzeichen laden
        for code, symbol in RESERVED.items():
            self.int_to_word[code] = symbol

        # Gespeicherte Map laden oder neu erstellen
        if os.path.exists(filepath):
            self._load()
        else:
            self._initialize_base_vocabulary()
            self._save()

    def _initialize_base_vocabulary(self):
        """Basis-Wortschatz initialisieren"""
        print(f"Initialisiere Basis-Wortschatz mit {len(BASE_VOCABULARY)} Wörtern...")
        for word in BASE_VOCABULARY:
            if word not in self.word_to_int:
                self._assign(word)

    def _assign(self, word):
        """Weist einem Wort den nächsten freien 16-bit Wert zu"""
        if self.next_id > 0xFFFF:
            raise OverflowError("16-bit Kapazität (65535 Wörter) erreicht!")
        code = self.next_id
        self.word_to_int[word] = code
        self.int_to_word[code] = word
        self.next_id += 1
        return code

    def encode(self, word, auto_add=True):
        """
        Wort → 16-bit Integer
        auto_add=True: Unbekannte Wörter werden automatisch hinzugefügt
        """
        if word in self.word_to_int:
            return self.word_to_int[word]
        if auto_add:
            code = self._assign(word)
            self._save()
            print(f"  + Neues Wort hinzugefügt: '{word}' → {self.format_code(code)}")
            return code
        return 0x0000  # UNBEKANNT

    def decode(self, code):
        """16-bit Integer → Wort"""
        return self.int_to_word.get(code, "<UNBEKANNT>")

    def encode_sentence(self, sentence, auto_add=True):
        """
        Satz → Liste von 16-bit Werten
        Berücksichtigt Satzzeichen als Steuerzeichen
        """
        import re
        result = [0x0001]  # SATZANFANG

        # Satzzeichen separat behandeln
        tokens = re.findall(r'\w+|[.,!?;]', sentence)

        for token in tokens:
            if token == ',':
                result.append(0x0003)  # KOMMA
            elif token == '?':
                result.append(0x0004)  # FRAGE
            elif token == '!':
                result.append(0x0005)  # AUSRUF
            elif token == '.':
                result.append(0x0002)  # SATZENDE
            else:
                result.append(self.encode(token.lower(), auto_add))

        result.append(0x0002)  # SATZENDE
        return result

    def decode_sequence(self, codes):
        """Liste von 16-bit Werten → lesbarer Text"""
        words = []
        for code in codes:
            word = self.decode(code)
            if word == "<SATZANFANG>":
                continue
            elif word == "<SATZENDE>":
                words.append(".")
            elif word == "<KOMMA>":
                words.append(",")
            elif word == "<FRAGE>":
                words.append("?")
            elif word == "<AUSRUF>":
                words.append("!")
            else:
                words.append(word)
        return " ".join(words).replace(" .", ".").replace(" ,", ",") \
                              .replace(" ?", "?").replace(" !", "!")

    def format_code(self, code):
        """Formatiert einen Code als Hex und Binär"""
        return f"0x{code:04X} ({code:016b})"

    def add_word(self, word):
        """Wort manuell hinzufügen"""
        if word in self.word_to_int:
            print(f"  Wort '{word}' existiert bereits: {self.format_code(self.word_to_int[word])}")
            return self.word_to_int[word]
        code = self._assign(word)
        self._save()
        print(f"  + '{word}' hinzugefügt: {self.format_code(code)}")
        return code

    def stats(self):
        """Statistiken ausgeben"""
        used = len(self.word_to_int)
        total = 0xFFFF - len(RESERVED)
        percent = (used / total) * 100
        print(f"\n{'='*50}")
        print(f"  Wörter im System:  {used:,}")
        print(f"  Reserviert:        {len(RESERVED)}")
        print(f"  Verfügbar:         {total - used:,}")
        print(f"  Kapazität genutzt: {percent:.2f}%")
        print(f"{'='*50}\n")

    def _save(self):
        """Persistente Speicherung"""
        data = {
            "next_id": self.next_id,
            "word_to_int": self.word_to_int
        }
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load(self):
        """Gespeicherte Map laden"""
        with open(self.filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.next_id = data["next_id"]
        self.word_to_int = data["word_to_int"]
        self.int_to_word = {int(v): k for k, v in self.word_to_int.items()}
        # Steuerzeichen wieder eintragen
        for code, symbol in RESERVED.items():
            self.int_to_word[code] = symbol
        print(f"Mapper geladen: {len(self.word_to_int)} Wörter")


# ============================================================
#  DEMO
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*50)
    print("  Symbiotic Methodology - 16-bit Word Mapper")
    print("="*50 + "\n")

    mapper = WordMapper()
    mapper.stats()

    # Beispiel 1: Einzelne Wörter
    print("--- Einzelne Wörter ---")
    test_words = ["hallo", "ich", "denken", "Architektur", "Bewusstsein"]
    for word in test_words:
        code = mapper.encode(word)
        print(f"  '{word}' → {mapper.format_code(code)}")

    # Beispiel 2: Satz kodieren
    print("\n--- Satz kodieren ---")
    satz = "ich denke also bin ich"
    codes = mapper.encode_sentence(satz)
    print(f"  Original:  '{satz}'")
    print(f"  Kodiert:   {[hex(c) for c in codes]}")
    print(f"  Dekodiert: '{mapper.decode_sequence(codes)}'")

    # Beispiel 3: Neues Wort dynamisch
    print("\n--- Dynamisches Hinzufügen ---")
    mapper.encode("Exokortex", auto_add=True)
    mapper.encode("Wertgewichtung", auto_add=True)
    mapper.encode("Tokenisierung", auto_add=True)

    mapper.stats()
