"""
OS-LUMOS | agent_de.py
======================
Deutscher Sprach-Agent – Schnittstelle zwischen User-Input und 64-bit Mapper.

Aufgaben:
  1. Deutschen Text empfangen
  2. Grammatik + Semantik via spaCy analysieren
  3. spaCy-Ergebnisse in OS-LUMOS Rollen/Kategorien übersetzen
  4. 64-bit Werte über WordMapper erzeugen
  5. Nur die 64-bit Werte zurückgeben – kein lesbarer Output nach außen

Abhängigkeiten:
  pip install spacy
  python -m spacy download de_core_news_sm

Nutzung:
  from agent_de import AgentDE
  agent = AgentDE()
  values = agent.process("ich denke also bin ich")
"""

import spacy
from word_mapper import WordMapper

# spaCy → OS-LUMOS Grammatikrollen Mapping
# spaCy POS/DEP Tags → unsere 64-bit Grammatik-IDs
SPACY_DEP_TO_ROLE = {
    "sb":      "SUBJEKT",           # Subjekt
    "oa":      "OBJEKT_DIREKT",     # Akkusativobjekt
    "da":      "OBJEKT_INDIREKT",   # Dativobjekt
    "root":    "PRAEDIKAT",         # Hauptverb
    "oc":      "PRAEDIKAT",         # Objektskomplement
    "rc":      "PRAEDIKAT",         # Relativsatz-Verb
    "mo":      "ADVERB",            # Modifikator/Adverbial
    "mnr":     "ADVERB",            # Modifikator nominal
    "nk":      "NOMEN_SUBJEKT",     # Nomenkern
    "pg":      "NOMEN_GENITIV",     # Genitivattribut
    "ag":      "NOMEN_GENITIV",     # Genitivattribut (alternativ)
    "op":      "NOMEN_OBJEKT",      # Präpositionalobjekt
    "app":     "EIGENNAME",         # Apposition
    "pm":      "PRAEPOSITION",      # Präpositionalmarker
    "par":     "INTERJEKTION",      # Parenthese
}

SPACY_POS_TO_ROLE = {
    "DET":     "ARTIKEL_DEF",       # Artikel (spaCy unterscheidet nicht immer)
    "ART":     "ARTIKEL_DEF",       # Artikel (deutsches Modell)
    "PRON":    "PRONOMEN_PERS",     # Pronomen allgemein
    "PPER":    "PRONOMEN_PERS",     # Personalpronomen
    "PPOSAT":  "PRONOMEN_POSS",     # Possessivpronomen attributiv
    "PPOSS":   "PRONOMEN_POSS",     # Possessivpronomen
    "PRELAT":  "PRONOMEN_REL",      # Relativpronomen
    "APPR":    "PRAEPOSITION",      # Präposition
    "APPRART": "PRAEPOSITION",      # Präposition + Artikel (im, am, zum...)
    "KON":     "KONJUNKTION_KOOR",  # koordinierende Konjunktion
    "KOUS":    "KONJUNKTION_SUB",   # subordinierende Konjunktion
    "ADV":     "ADVERB",            # Adverb
    "ADJA":    "ADJEKTIV_ATTR",     # attributives Adjektiv
    "ADJD":    "ADJEKTIV_PRED",     # prädikatives Adjektiv
    "CARD":    "ZAHL",              # Kardinalzahl
    "NE":      "EIGENNAME",         # Eigenname
    "ITJ":     "INTERJEKTION",      # Interjektion
}

# spaCy NER + POS → OS-LUMOS Semantik-Kategorien
SPACY_ENT_TO_SEMANTIC = {
    "PER":   "PERSON",
    "LOC":   "ORT",
    "ORG":   "TECHNIK",
    "DATE":  "ZEIT",
    "TIME":  "ZEIT",
    "MISC":  "ABSTRAKT",
}

SPACY_POS_TO_SEMANTIC = {
    "PPER":  "PERSON",
    "PPOSAT":"PERSON",
    "NE":    "EIGENNAME",
    "APPR":  "BEZIEHUNG",
    "APPRART":"BEZIEHUNG",
    "KON":   "BEZIEHUNG",
    "KOUS":  "LOGIK",
    "ADV":   "LOGIK",
    "CARD":  "MENGE",
    "ITJ":   "KOMMUNIKATION",
}

# Semantik aus Lemma (bekannte Konzepte)
LEMMA_TO_SEMANTIC = {
    # Personen
    "mensch": "PERSON", "mann": "PERSON", "frau": "PERSON",
    "kind": "PERSON", "person": "PERSON",
    # Orte
    "stadt": "ORT", "land": "ORT", "haus": "ORT",
    "weg": "ORT", "ort": "ORT", "raum": "ORT",
    # Zeit
    "zeit": "ZEIT", "tag": "ZEIT", "jahr": "ZEIT",
    "moment": "ZEIT", "stunde": "ZEIT",
    # Technik
    "system": "TECHNIK", "computer": "TECHNIK", "code": "TECHNIK",
    "maschine": "TECHNIK", "programm": "TECHNIK",
    # Abstrakt
    "idee": "ABSTRAKT", "gedanke": "ABSTRAKT", "konzept": "ABSTRAKT",
    "bedeutung": "ABSTRAKT", "theorie": "ABSTRAKT",
    # Ethik
    "wert": "ETHIK", "ethik": "ETHIK", "moral": "ETHIK",
    "recht": "ETHIK", "pflicht": "ETHIK",
    # Kommunikation
    "wort": "KOMMUNIKATION", "sprache": "KOMMUNIKATION",
    "frage": "KOMMUNIKATION", "antwort": "KOMMUNIKATION",
    # Emotion
    "gefühl": "EMOTION", "freude": "EMOTION", "angst": "EMOTION",
    # Wissenschaft
    "forschung": "WISSENSCHAFT", "theorie": "WISSENSCHAFT",
    "experiment": "WISSENSCHAFT",
    # Handlung (Verben)
    "gehen": "HANDLUNG", "kommen": "HANDLUNG", "machen": "HANDLUNG",
    "denken": "HANDLUNG", "sehen": "HANDLUNG", "sagen": "HANDLUNG",
}


class AgentDE:
    """
    Deutscher Sprach-Agent für OS-LUMOS.
    Übersetzt deutschen Text in 64-bit Werte via spaCy + WordMapper.
    """

    def __init__(self, model="de_core_news_sm"):
        print("OS-LUMOS | Agent DE wird initialisiert...")
        try:
            self.nlp = spacy.load(model)
        except OSError:
            raise OSError(
                f"spaCy Modell '{model}' nicht gefunden.\n"
                f"Bitte installieren:\n"
                f"  python -m spacy download {model}"
            )
        self.mapper = WordMapper()
        print("Agent DE bereit.\n")

    # ----------------------------------------------------------
    #  HAUPTMETHODE – einziger öffentlicher Output
    # ----------------------------------------------------------

    def process(self, text: str) -> list:
        """
        Deutschen Text → Liste von 64-bit Werten.
        Das ist der einzige Output nach außen.
        """
        doc = self.nlp(text)
        result = []

        for sent in doc.sents:
            result.append((0x00000001 << 32) | 0x00000000)  # SATZANFANG

            for token in sent:
                if token.is_space:
                    continue

                # Satzzeichen als Steuerzeichen
                if token.is_punct:
                    result.append(self._punct_to_control(token.text))
                    continue

                # Grammatikrolle bestimmen
                role = self._resolve_role(token)

                # Semantische Kategorie bestimmen
                semantic = self._resolve_semantic(token, doc)

                # 64-bit Wert erzeugen
                value = self.mapper.encode_64(
                    token.text,
                    role,
                    semantic,
                    auto_add=True
                )
                result.append(value)

            result.append((0x00000002 << 32) | 0x00000000)  # SATZENDE

        return result

    # ----------------------------------------------------------
    #  INTERNE HILFSMETHODEN
    # ----------------------------------------------------------

    def _resolve_role(self, token) -> str:
        """spaCy Token → OS-LUMOS Grammatikrolle"""
        # 1. Dependency-Tag hat Vorrang (syntaktisch präziser)
        role = SPACY_DEP_TO_ROLE.get(token.dep_)
        if role:
            return role

        # 2. Fallback auf POS-Tag
        role = SPACY_POS_TO_ROLE.get(token.tag_)
        if role:
            return role

        # 3. Grober POS Fallback
        if token.pos_ == "VERB" or token.pos_ == "AUX":
            return "PRAEDIKAT"
        if token.pos_ == "NOUN" or token.pos_ == "PROPN":
            return "NOMEN_SUBJEKT"
        if token.pos_ == "ADJ":
            return "ADJEKTIV_ATTR"
        if token.pos_ == "ADV":
            return "ADVERB"

        return "UNBEKANNT"

    def _resolve_semantic(self, token, doc) -> str:
        """spaCy Token → OS-LUMOS Semantikkategorie"""
        # 1. Named Entity hat höchste Priorität
        if token.ent_type_:
            sem = SPACY_ENT_TO_SEMANTIC.get(token.ent_type_)
            if sem:
                return sem

        # 2. Bekanntes Lemma
        sem = LEMMA_TO_SEMANTIC.get(token.lemma_.lower())
        if sem:
            return sem

        # 3. POS-basiert
        sem = SPACY_POS_TO_SEMANTIC.get(token.tag_)
        if sem:
            return sem

        # 4. Grober POS Fallback
        if token.pos_ in ["VERB", "AUX"]:
            return "HANDLUNG"
        if token.pos_ == "ADJ":
            return "EIGENSCHAFT"
        if token.pos_ in ["NOUN", "PROPN"]:
            return "ABSTRAKT"
        if token.pos_ in ["ADP", "CCONJ", "SCONJ"]:
            return "BEZIEHUNG"

        return "UNBEKANNT"

    def _punct_to_control(self, punct: str) -> int:
        """Satzzeichen → 64-bit Steuerzeichen"""
        mapping = {
            ",": 0x00000003,
            "?": 0x00000004,
            "!": 0x00000005,
            ";": 0x00000006,
            "\n": 0x00000007,
        }
        code = mapping.get(punct, 0x00000002)  # Default: SATZENDE
        return (code << 32) | 0x00000000


# ============================================================
#  DEMO (wird nicht ausgeführt wenn als Modul importiert)
# ============================================================
if __name__ == "__main__":
    agent = AgentDE()

    test_sentences = [
        "ich denke also bin ich",
        "den Mann sieht die Frau",
        "das System verarbeitet keine Wahrscheinlichkeiten",
        "Ethik ist das Fundament des Denkens",
    ]

    for satz in test_sentences:
        print(f"Input:  '{satz}'")
        values = agent.process(satz)
        # Nur 64-bit Werte – kein lesbarer Output
        print(f"Output: {[hex(v) for v in values]}\n")
