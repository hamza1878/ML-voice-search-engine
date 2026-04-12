"""
MOVIROO — scripts/dialog.py

Mode dialogue interactif :
  1. Lit la saisie utilisateur (texte ou voix à venir)
  2. Extrait les entités via le modèle spaCy (ou BERT si dispo)
  3. Pose des questions vocales pour les champs manquants
  4. Confirme la réservation en langue détectée
  5. Synthèse vocale multilingue via pyttsx3

Usage:
    python scripts/dialog.py
    python scripts/dialog.py --model bert
    python scripts/dialog.py --no-tts          # désactiver la voix
"""

import sys
import json
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.normalization import postprocess
from config.knowledge     import LANG_MARKERS, GOLD_EXAMPLES

# ─────────────────────────────────────────────────────────────
# TTS ENGINE
# ─────────────────────────────────────────────────────────────

class TTSEngine:
    """Moteur de synthèse vocale multilingue via pyttsx3."""

    # Mapping langue détectée → pattern de voix à chercher
    LANG_VOICE_HINTS = {
        "FR": ["french", "fr_", "fr-", "français", "amelie", "thomas"],
        "EN": ["english", "en_", "en-", "david", "zira", "alex"],
        "AR": ["arabic", "ar_", "ar-", "عربي"],
        "TN": ["french", "fr_", "arabic"],   # tunisien : fallback FR puis AR
    }

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self._engine = None
        self._voices = []
        if enabled:
            self._init_engine()

    def _init_engine(self):
        try:
            import pyttsx3
            self._engine = pyttsx3.init()
            self._voices = self._engine.getProperty("voices")
            self._engine.setProperty("rate", 160)
            print(f"🔊 TTS initialisé — {len(self._voices)} voix disponibles")
        except Exception as e:
            print(f"⚠  TTS non disponible : {e}")
            self.enabled = False

    def _find_voice(self, lang: str) -> str | None:
        """Retourne l'ID de la voix la plus adaptée à la langue."""
        hints = self.LANG_VOICE_HINTS.get(lang, ["french", "english"])
        for voice in self._voices:
            name_low = voice.name.lower()
            langs_low = [l.lower() if isinstance(l, str) else "" for l in (voice.languages or [])]
            for hint in hints:
                if hint in name_low or any(hint in l for l in langs_low):
                    return voice.id
        # Fallback : première voix disponible
        return self._voices[0].id if self._voices else None

    def speak(self, text: str, lang: str = "FR") -> None:
        """Synthèse vocale. Ne fait rien si TTS désactivé."""
        if not self.enabled or not self._engine:
            return
        voice_id = self._find_voice(lang)
        if voice_id:
            self._engine.setProperty("voice", voice_id)
        self._engine.say(text)
        self._engine.runAndWait()

    def list_voices(self) -> None:
        """Affiche les voix disponibles (debug)."""
        for v in self._voices:
            print(f"  [{v.id}] {v.name}  langs={v.languages}")


# ─────────────────────────────────────────────────────────────
# LANGUAGE DETECTION
# ─────────────────────────────────────────────────────────────

def detect_language(text: str) -> str:
    """
    Détection de langue pilotée par LANG_MARKERS (config/knowledge.py).
    Score = nb de trigger words de chaque langue présents dans le texte.
    Retourne : 'TN' | 'FR' | 'EN' | 'AR'
    """
    t = text.lower()
    scores = {
        lang: sum(marker in t for marker in markers)
        for lang, markers in LANG_MARKERS.items()
    }
    best_lang  = max(scores, key=scores.get)
    best_score = scores[best_lang]

    # Tie-break TN vs AR : si arabique présent, préférer AR
    if best_score == 0:
        # Aucun marker connu → heuristique script
        if any("\u0600" <= c <= "\u06ff" for c in text):
            return "AR"
        return "FR"   # défaut latin

    # TN et AR peuvent avoir les mêmes scores sur des mots partagés
    # → si présence de caractères arabes, AR prioritaire sauf si TN a plus
    if best_lang == "AR" and scores["TN"] >= scores["AR"]:
        best_lang = "TN"

    return best_lang


# ─────────────────────────────────────────────────────────────
# QUESTIONS MULTILINGUES
# ─────────────────────────────────────────────────────────────

QUESTIONS: dict[str, dict[str, str]] = {
    "destination": {
        "TN": "Wein tebghi temchi? (Destination?)",
        "FR": "Où souhaitez-vous aller ?",
        "EN": "Where would you like to go?",
        "AR": "إلى أين تريد الذهاب؟",
    },
    "date": {
        "TN": "Wa9tesh? (Quel jour?)",
        "FR": "Pour quel jour ?",
        "EN": "Which day?",
        "AR": "في أي يوم؟",
    },
    "time": {
        "TN": "Fi qaddesh el-sa3a? (À quelle heure?)",
        "FR": "À quelle heure ?",
        "EN": "At what time?",
        "AR": "في أي ساعة؟",
    },
}

CONFIRMATIONS: dict[str, str] = {
    "TN": "Mrigel! Taxi men {departure} lel {destination} {date} fi {time}. Bekri bekri!",
    "FR": "Parfait ! Taxi de {departure} vers {destination} le {date} à {time}.",
    "EN": "Great! Taxi from {departure} to {destination} on {date} at {time}.",
    "AR": "ممتاز! تاكسي من {departure} إلى {destination} يوم {date} في {time}.",
}

MISSING_WARN: dict[str, str] = {
    "TN": "⚠  Nakso : {fields}",
    "FR": "⚠  Informations manquantes : {fields}",
    "EN": "⚠  Missing fields: {fields}",
    "AR": "⚠  معلومات ناقصة: {fields}",
}


# ─────────────────────────────────────────────────────────────
# NER WRAPPER
# ─────────────────────────────────────────────────────────────

class NERModel:
    """Wrapper unifié autour des modèles spaCy et BERT."""

    def __init__(self, model_type: str = "spacy"):
        self.model_type = model_type
        self._nlp = None
        self._pipe = None
        self._load()

    def _load(self):
        model_path = ROOT / "models" / self.model_type
        if not model_path.exists():
            print(f"⚠  Modèle '{self.model_type}' introuvable à {model_path}")
            print("   → Mode fallback : normalisation uniquement (sans NER)")
            return

        if self.model_type == "spacy":
            import spacy
            self._nlp = spacy.load(model_path)
            print(f"✅  Modèle spaCy chargé : {model_path}")

        elif self.model_type == "bert":
            from transformers import pipeline
            self._pipe = pipeline(
                "token-classification",
                model=str(model_path),
                aggregation_strategy="simple",
            )
            print(f"✅  Modèle BERT chargé : {model_path}")

    def predict(self, text: str) -> dict:
        raw = {"destination": None, "departure": None, "date": None, "time": None}

        if self._nlp:
            doc = self._nlp(text.lower())
            for ent in doc.ents:
                field = ent.label_.lower()
                if field in raw and raw[field] is None:
                    raw[field] = ent.text

        elif self._pipe:
            entities = self._pipe(text)
            for ent in entities:
                field = ent["entity_group"].lower()
                if field in raw and raw[field] is None:
                    raw[field] = ent["word"].strip()

        return postprocess(raw, text)


# ─────────────────────────────────────────────────────────────
# DIALOG MANAGER
# ─────────────────────────────────────────────────────────────

class DialogManager:
    """
    Gère le dialogue multi-tour pour collecter les 4 champs.
    Pose des questions vocales pour les champs manquants.
    """

    SEP = "─" * 60

    def __init__(self, ner: NERModel, tts: TTSEngine):
        self.ner = ner
        self.tts = tts

    # ── Utilitaires ──────────────────────────────────────────

    def _ask(self, field: str, lang: str) -> str:
        question = QUESTIONS[field][lang]
        print(f"\n❓  {question}")
        self.tts.speak(question, lang)
        return input("   > ").strip()

    def _confirm(self, result: dict, lang: str) -> None:
        tpl = CONFIRMATIONS.get(lang, CONFIRMATIONS["FR"])
        msg = tpl.format(
            departure=result.get("departure") or "position actuelle",
            destination=result.get("destination") or "?",
            date=result.get("date") or "?",
            time=result.get("time") or "?",
        )
        print(f"\n✅  {msg}")
        self.tts.speak(msg, lang)

    def _print_result(self, result: dict) -> None:
        print(f"\n{'─'*40}")
        print(f"  🗺  Destination : {result.get('destination') or '—'}")
        print(f"  🚩  Départ      : {result.get('departure')  or '—'}")
        print(f"  📅  Date        : {result.get('date')       or '—'}")
        print(f"  🕐  Heure       : {result.get('time')       or '—'}")
        if result.get("missing_fields"):
            print(f"  ⚠  Manquants   : {', '.join(result['missing_fields'])}")
        print(f"{'─'*40}")

    # ── Tour principal ───────────────────────────────────────

    def run_once(self, user_input: str) -> dict:
        """
        Traite un message utilisateur, pose des questions pour
        les champs manquants, retourne le résultat final.
        """
        lang = detect_language(user_input)
        print(f"🌐 Langue détectée : {lang}")

        result = self.ner.predict(user_input)
        self._print_result(result)

        # ── Questions pour les champs manquants ──────────────
        for field in list(result.get("missing_fields", [])):
            answer = self._ask(field, lang)
            if answer:
                # On re-prédit sur la réponse partielle
                partial = self.ner.predict(answer)
                if partial.get(field):
                    result[field] = partial[field]
                else:
                    # Fallback : utiliser directement la réponse brute
                    from config.normalization import (
                        normalize_date, normalize_time, normalize_location
                    )
                    if field == "date":
                        result["date"] = normalize_date(answer)
                    elif field == "time":
                        result["time"] = normalize_time(answer)
                    elif field == "destination":
                        result["destination"] = normalize_location(answer)

        # ── Recalcul des champs manquants ────────────────────
        result["missing_fields"] = [
            f for f in ["destination", "date", "time"] if not result.get(f)
        ]

        if not result.get("missing_fields"):
            self._confirm(result, lang)
        else:
            warn = MISSING_WARN.get(lang, MISSING_WARN["FR"])
            msg = warn.format(fields=", ".join(result["missing_fields"]))
            print(f"\n{msg}")

        return result

    # ── Boucle interactive ───────────────────────────────────

    def run_loop(self) -> None:
        print(f"\n{self.SEP}")
        print("🚕  MOVIROO — Mode Dialogue")
        print("   Saisissez votre demande de taxi (q pour quitter)")
        print(f"{self.SEP}\n")

        while True:
            try:
                user_input = input("📝 > ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n👋  Au revoir !")
                break

            if not user_input:
                continue
            if user_input.lower() in ("q", "quit", "exit", "خروج"):
                print("👋  Au revoir !")
                break

            result = self.run_once(user_input)
            print("\n" + json.dumps(result, ensure_ascii=False, indent=2))
            print(f"\n{self.SEP}")


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="MOVIROO — Mode dialogue interactif")
    parser.add_argument("--model",  default="spacy", choices=["spacy", "bert"],
                        help="Modèle NER à utiliser (défaut: spacy)")
    parser.add_argument("--no-tts", action="store_true",
                        help="Désactiver la synthèse vocale")
    parser.add_argument("--voices", action="store_true",
                        help="Lister les voix TTS disponibles")
    args = parser.parse_args()

    tts = TTSEngine(enabled=not args.no_tts)

    if args.voices:
        tts.list_voices()
        return

    ner = NERModel(model_type=args.model)
    dialog = DialogManager(ner=ner, tts=tts)
    dialog.run_loop()


if __name__ == "__main__":
    main()