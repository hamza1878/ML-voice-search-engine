# """
# MOVIROO — scripts/dialog.py

# Mode dialogue interactif  (CLI)  +  Mode API  (sans stdin).

# API mode  → utiliser  DialogManager.extract_only(text)
# CLI mode  → utiliser  DialogManager.run_loop()
# """

# import sys
# import json
# import argparse
# import threading
# from pathlib import Path

# ROOT = Path(__file__).resolve().parent.parent
# sys.path.insert(0, str(ROOT))

# from config.normalization import postprocess
# from config.knowledge     import LANG_MARKERS, GOLD_EXAMPLES


# # ─────────────────────────────────────────────────────────────
# # TTS ENGINE
# # ─────────────────────────────────────────────────────────────

# LANG_VOICE_HINTS = {
#     "FR": ["french", "fr_", "fr-", "français", "amelie", "thomas"],
#     "EN": ["english", "en_", "en-", "david", "zira", "alex"],
#     "AR": ["arabic", "ar_", "ar-", "عربي"],
#     "TN": ["french", "fr_", "arabic"],
# }


# def _speak_in_thread(text: str, lang: str) -> None:
#     def _run():
#         try:
#             import pyttsx3
#             engine = pyttsx3.init()
#             engine.setProperty("rate", 160)
#             voices = engine.getProperty("voices") or []

#             hints    = LANG_VOICE_HINTS.get(lang, ["french", "english"])
#             voice_id = None
#             for voice in voices:
#                 name_low  = voice.name.lower()
#                 langs_low = [
#                     l.lower() if isinstance(l, str) else ""
#                     for l in (voice.languages or [])
#                 ]
#                 for hint in hints:
#                     if hint in name_low or any(hint in l for l in langs_low):
#                         voice_id = voice.id
#                         break
#                 if voice_id:
#                     break

#             if not voice_id and voices:
#                 voice_id = voices[0].id
#             if voice_id:
#                 engine.setProperty("voice", voice_id)

#             engine.say(text)
#             engine.runAndWait()
#             engine.stop()
#         except Exception as e:
#             print(f"⚠  TTS erreur : {e}")

#     t = threading.Thread(target=_run, daemon=True)
#     t.start()
#     t.join()


# class TTSEngine:
#     def __init__(self, enabled: bool = True):
#         self.enabled = enabled
#         self._voices = []
#         if enabled:
#             self._check_available()

#     def _check_available(self):
#         try:
#             import pyttsx3
#             engine = pyttsx3.init()
#             self._voices = engine.getProperty("voices") or []
#             engine.stop()
#             print(f"🔊 TTS disponible — {len(self._voices)} voix détectées")
#         except Exception as e:
#             print(f"⚠  TTS non disponible : {e}")
#             self.enabled = False

#     def speak(self, text: str, lang: str = "FR") -> None:
#         if not self.enabled:
#             return
#         _speak_in_thread(text, lang)

#     def list_voices(self) -> None:
#         for v in self._voices:
#             print(f"  [{v.id}] {v.name}  langs={v.languages}")


# # ─────────────────────────────────────────────────────────────
# # LANGUAGE DETECTION
# # ─────────────────────────────────────────────────────────────

# def detect_language(text: str) -> str:
#     t = text.lower()
#     scores = {
#         lang: sum(marker in t for marker in markers)
#         for lang, markers in LANG_MARKERS.items()
#     }
#     best_lang  = max(scores, key=scores.get)
#     best_score = scores[best_lang]

#     if best_score == 0:
#         if any("\u0600" <= c <= "\u06ff" for c in text):
#             return "AR"
#         return "FR"

#     if best_lang == "AR" and scores["TN"] >= scores["AR"]:
#         best_lang = "TN"

#     return best_lang


# # ─────────────────────────────────────────────────────────────
# # QUESTIONS / CONFIRMATIONS
# # ─────────────────────────────────────────────────────────────

# QUESTIONS: dict[str, dict[str, str]] = {
#     "destination": {
#         "TN": "Wein tebghi temchi? (Destination?)",
#         "FR": "Où souhaitez-vous aller ?",
#         "EN": "Where would you like to go?",
#         "AR": "إلى أين تريد الذهاب؟",
#     },
#     "date": {
#         "TN": "Wa9tesh? (Quel jour?)",
#         "FR": "Pour quel jour ?",
#         "EN": "Which day?",
#         "AR": "في أي يوم؟",
#     },
#     "time": {
#         "TN": "Fi qaddesh el-sa3a? (À quelle heure?)",
#         "FR": "À quelle heure ?",
#         "EN": "At what time?",
#         "AR": "في أي ساعة؟",
#     },
# }

# CONFIRMATIONS: dict[str, str] = {
#     "TN": "Mrigel! Taxi men {departure} lel {destination} {date} fi {time}. Bekri bekri!",
#     "FR": "Parfait ! Taxi de {departure} vers {destination} le {date} à {time}.",
#     "EN": "Great! Taxi from {departure} to {destination} on {date} at {time}.",
#     "AR": "ممتاز! تاكسي من {departure} إلى {destination} يوم {date} في {time}.",
# }

# MISSING_WARN: dict[str, str] = {
#     "TN": "⚠  Nakso : {fields}",
#     "FR": "⚠  Informations manquantes : {fields}",
#     "EN": "⚠  Missing fields: {fields}",
#     "AR": "⚠  معلومات ناقصة: {fields}",
# }


# # ─────────────────────────────────────────────────────────────
# # NER WRAPPER
# # ─────────────────────────────────────────────────────────────

# class NERModel:
#     def __init__(self, model_type: str = "spacy"):
#         self.model_type = model_type
#         self._nlp  = None
#         self._pipe = None
#         self._load()

#     def _load(self):
#         model_path = ROOT / "models" / self.model_type
#         if not model_path.exists():
#             print(f"⚠  Modèle '{self.model_type}' introuvable à {model_path}")
#             print("   → Mode fallback : normalisation uniquement (sans NER)")
#             return

#         if self.model_type == "spacy":
#             import spacy
#             self._nlp = spacy.load(model_path)
#             print(f"✅  Modèle spaCy chargé : {model_path}")

#         elif self.model_type == "bert":
#             from transformers import pipeline
#             self._pipe = pipeline(
#                 "token-classification",
#                 model=str(model_path),
#                 aggregation_strategy="simple",
#             )
#             print(f"✅  Modèle BERT chargé : {model_path}")

#     def predict(self, text: str) -> dict:
#         raw = {"destination": None, "departure": None, "date": None, "time": None}

#         if self._nlp:
#             doc = self._nlp(text.lower())
#             for ent in doc.ents:
#                 field = ent.label_.lower()
#                 if field in raw and raw[field] is None:
#                     raw[field] = ent.text

#         elif self._pipe:
#             entities = self._pipe(text)
#             for ent in entities:
#                 field = ent["entity_group"].lower()
#                 if field in raw and raw[field] is None:
#                     raw[field] = ent["word"].strip()

#         return postprocess(raw, text)


# # ─────────────────────────────────────────────────────────────
# # DIALOG MANAGER
# # ─────────────────────────────────────────────────────────────

# class DialogManager:
#     """
#     Deux modes :
#       • extract_only(text)  → API mode  — pas de stdin, retourne dict
#       • run_once(text)      → CLI mode  — pose les questions manquantes
#       • run_loop()          → CLI mode  — boucle interactive
#     """

#     SEP = "─" * 60

#     def __init__(self, ner: NERModel, tts: TTSEngine):
#         self.ner = ner
#         self.tts = tts

#     # ── API MODE ─────────────────────────────────────────────

#     def extract_only(self, text: str) -> dict:
#         """
#         Mode API : extrait les entités sans poser de questions.
#         Utilisé directement par FastAPI après transcription Whisper.

#         Retourne :
#         {
#           "destination":    str | None,
#           "departure":      str | None,
#           "date":           str | None,
#           "time":           str | None,
#           "missing_fields": list[str],
#           "lang":           str,
#           "confirmation":   str | None,
#         }
#         """
#         lang   = detect_language(text)
#         result = self.ner.predict(text)

#         # Calcul des champs manquants
#         result["missing_fields"] = [
#             f for f in ["destination", "date", "time"] if not result.get(f)
#         ]
#         result["lang"] = lang

#         # Confirmation seulement si tout est présent
#         if not result["missing_fields"]:
#             result["confirmation"] = self._build_confirmation(result, lang)
#         else:
#             result["confirmation"] = None

#         return result

#     def _build_confirmation(self, result: dict, lang: str) -> str:
#         tpl = CONFIRMATIONS.get(lang, CONFIRMATIONS["FR"])
#         return tpl.format(
#             departure=result.get("departure") or "position actuelle",
#             destination=result.get("destination") or "?",
#             date=result.get("date") or "?",
#             time=result.get("time") or "?",
#         )

#     # ── CLI MODE ─────────────────────────────────────────────

#     def _ask(self, field: str, lang: str) -> str:
#         question = QUESTIONS[field][lang]
#         print(f"\n❓  {question}")
#         self.tts.speak(question, lang)
#         return input("   > ").strip()

#     def _confirm(self, result: dict, lang: str) -> None:
#         msg = self._build_confirmation(result, lang)
#         print(f"\n✅  {msg}")
#         self.tts.speak(msg, lang)

#     def _print_result(self, result: dict) -> None:
#         print(f"\n{'─'*40}")
#         print(f"  🗺  Destination : {result.get('destination') or '—'}")
#         print(f"  🚩  Départ      : {result.get('departure')  or '—'}")
#         print(f"  📅  Date        : {result.get('date')       or '—'}")
#         print(f"  🕐  Heure       : {result.get('time')       or '—'}")
#         if result.get("missing_fields"):
#             print(f"  ⚠  Manquants   : {', '.join(result['missing_fields'])}")
#         print(f"{'─'*40}")

#     def run_once(self, user_input: str) -> dict:
#         lang   = detect_language(user_input)
#         result = self.ner.predict(user_input)
#         self._print_result(result)

#         for field in list(result.get("missing_fields", [])):
#             answer = self._ask(field, lang)
#             if answer:
#                 partial = self.ner.predict(answer)
#                 if partial.get(field):
#                     result[field] = partial[field]
#                 else:
#                     from config.normalization import (
#                         normalize_date, normalize_time, normalize_location
#                     )
#                     if field == "date":
#                         result["date"] = normalize_date(answer)
#                     elif field == "time":
#                         result["time"] = normalize_time(answer)
#                     elif field == "destination":
#                         result["destination"] = normalize_location(answer)

#         result["missing_fields"] = [
#             f for f in ["destination", "date", "time"] if not result.get(f)
#         ]

#         if not result.get("missing_fields"):
#             self._confirm(result, lang)
#         else:
#             warn = MISSING_WARN.get(lang, MISSING_WARN["FR"])
#             msg  = warn.format(fields=", ".join(result["missing_fields"]))
#             print(f"\n{msg}")
#             self.tts.speak(msg, lang)

#         return result

#     def run_loop(self) -> None:
#         print(f"\n{self.SEP}")
#         print("🚕  MOVIROO — Mode Dialogue")
#         print("   Saisissez votre demande de taxi (q pour quitter)")
#         print(f"{self.SEP}\n")

#         while True:
#             try:
#                 user_input = input("📝 > ").strip()
#             except (EOFError, KeyboardInterrupt):
#                 print("\n👋  Au revoir !")
#                 break

#             if not user_input:
#                 continue
#             if user_input.lower() in ("q", "quit", "exit", "خروج"):
#                 print("👋  Au revoir !")
#                 break

#             result = self.run_once(user_input)
#             print("\n" + json.dumps(result, ensure_ascii=False, indent=2))
#             print(f"\n{self.SEP}")


# # ─────────────────────────────────────────────────────────────
# # MAIN  (CLI uniquement)
# # ─────────────────────────────────────────────────────────────

# def main():
#     parser = argparse.ArgumentParser(description="MOVIROO — Mode dialogue interactif")
#     parser.add_argument("--model",  default="spacy", choices=["spacy", "bert"])
#     parser.add_argument("--no-tts", action="store_true")
#     parser.add_argument("--voices", action="store_true")
#     args = parser.parse_args()

#     tts = TTSEngine(enabled=not args.no_tts)

#     if args.voices:
#         tts.list_voices()
#         return

#     ner    = NERModel(model_type=args.model)
#     dialog = DialogManager(ner=ner, tts=tts)
#     dialog.run_loop()


# if __name__ == "__main__":
#     main()
"""
MOVIROO — backend/main.py  (v6.0 — corrigé + hybride)

Pipeline complet :
  1. POST /transcribe  → faster-whisper → texte brut
  2. Normalisation lang (whisper → "fr" / "ar" / "en" / "tn")
  3. Détection intent : "taxi_booking" | "search"
  4. Si taxi_booking  → hybrid_predict (BERT + spaCy) → NER → champs manquants → questions vocales
  5. Si search        → retourne texte pour moteur de recherche
  6. POST /answer     → réponse vocale pour un champ manquant (contexte fusionné)
  7. POST /dialog     → texte direct (debug / test)
"""

import os
import sys
import tempfile
import logging
from pathlib import Path
from typing import Optional

from faster_whisper import WhisperModel
import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# ── Import du modèle hybride BERT + spaCy ──────────────────
from scripts.hybrid import hybrid_predict, _load_spacy, _load_bert

# ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(title="MOVIROO API", version="6.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Chargement des modèles une seule fois au démarrage ───────
WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL", "small")
whisper_model = WhisperModel(WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")
logger.info("Whisper ✓  (model=%s)", WHISPER_MODEL_SIZE)

_nlp  = _load_spacy()
logger.info("spaCy ✓")

_pipe = _load_bert()
logger.info("BERT ✓")

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".webm", ".flac", ".mp4"}

# ── Mapping langue Whisper → code ISO 2 lettres ─────────────
_LANG_MAP = {
    "arabic":   "ar",
    "french":   "fr",
    "english":  "en",
    "tunisian": "tn",
}

# ── Mots-clés pour la détection d'intent ────────────────────
TAXI_KEYWORDS = {
    "fr": ["taxi", "aller", "départ", "destination", "réserver", "réservation",
           "amène", "conduis", "vers", "depuis", "de ", "à "],
    "ar": ["تاكسي", "اذهب", "أريد", "وصول", "مغادرة", "إلى", "من"],
    "en": ["taxi", "cab", "ride", "go to", "take me", "from", "to", "book"],
    "tn": ["taxi", "nemchi", "nroh", "wين", "men", "lel", "nheb", "bech", "roh"],
}

# ── Questions par champ et par langue ───────────────────────
QUESTIONS = {
    "destination": {
        "fr": "Où souhaitez-vous aller ?",
        "ar": "إلى أين تريد الذهاب ؟",
        "en": "Where would you like to go?",
        "tn": "Wين تحب تمشي ؟",
    },
    "departure": {
        "fr": "D'où partez-vous ?",
        "ar": "من أين تنطلق ؟",
        "en": "Where are you departing from?",
        "tn": "Mnين تنطلق ؟",
    },
    "date": {
        "fr": "Quelle date souhaitez-vous ?",
        "ar": "ما هو تاريخ الرحلة ؟",
        "en": "What date would you like?",
        "tn": "Enti فاش تحب تمشي ؟",
    },
    "time": {
        "fr": "À quelle heure ?",
        "ar": "في أي وقت ؟",
        "en": "At what time?",
        "tn": "Wقتاش بالضبط ؟",
    },
}

CONFIRMATIONS = {
    "fr": "Taxi de {departure} vers {destination} le {date} à {time}. Confirmez-vous ?",
    "ar": "تاكسي من {departure} إلى {destination} يوم {date} في {time}. هل تؤكد ؟",
    "en": "Taxi from {departure} to {destination} on {date} at {time}. Do you confirm?",
    "tn": "Taxi من {departure} لـ {destination} يوم {date} في {time}. تأكد ؟",
}

DEFAULT_DEPARTURE = "current_location"


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def normalize_lang(whisper_lang: str) -> str:
    """
    Normalise le code langue renvoyé par Whisper vers un code ISO 2 lettres.
    Whisper peut renvoyer "arabic", "ar", "french", "fr", etc.
    Fallback → "fr".
    """
    if not whisper_lang:
        return "fr"
    key = whisper_lang.lower().strip()
    # Essai direct (code 2 lettres déjà correct)
    if len(key) == 2:
        return key
    # Essai via le mapping texte complet → code
    return _LANG_MAP.get(key, key[:2])


def detect_intent(text: str, lang: str) -> str:
    """
    Retourne 'taxi_booking' si des mots-clés taxi sont détectés, sinon 'search'.
    Vérifie les mots-clés de la langue détectée ET de l'anglais (fallback universel).
    """
    text_lower = text.lower()
    keywords = TAXI_KEYWORDS.get(lang, []) + TAXI_KEYWORDS.get("en", [])
    for kw in keywords:
        if kw in text_lower:
            return "taxi_booking"
    return "search"


def extract_entities(text: str) -> dict:
    """
    Appelle le pipeline hybride BERT + spaCy, applique la normalisation,
    puis calcule missing_fields.
    Si departure n'est pas détecté → on met DEFAULT_DEPARTURE (current_location).
    """
    result = hybrid_predict(text, nlp=_nlp, pipe=_pipe)

    # Heuristique : si pas de départ détecté, on part du lieu courant
    if not result.get("departure"):
        result["departure"] = DEFAULT_DEPARTURE

    result["missing_fields"] = [
        f for f in ["destination", "departure", "date", "time"]
        if not result.get(f)
    ]
    return result


def build_confirmation(entities: dict, lang: str) -> Optional[str]:
    """Retourne la phrase de confirmation si tous les champs sont remplis."""
    if entities.get("missing_fields"):
        return None
    tpl = CONFIRMATIONS.get(lang, CONFIRMATIONS["fr"])
    return tpl.format(
        departure=entities.get("departure")    or DEFAULT_DEPARTURE,
        destination=entities.get("destination") or "?",
        date=entities.get("date")               or "?",
        time=entities.get("time")               or "?",
    )


def build_next_question(missing: list, lang: str) -> Optional[dict]:
    """
    Retourne le prochain champ manquant et la question à poser.
    Une seule question à la fois (missing[0]).
    """
    if not missing:
        return None
    field = missing[0]
    lang_questions = QUESTIONS.get(field, {})
    question = lang_questions.get(lang) or lang_questions.get("fr", "?")
    return {"field": field, "question": question}


async def _transcribe_file(file: UploadFile) -> tuple[str, str]:
    """
    Sauvegarde le fichier audio dans un temp, le transcrit avec Whisper,
    retourne (texte_brut, langue_normalisée).
    """
    suffix = Path(file.filename or "audio.wav").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(415, f"Format non supporté : {suffix}")

    audio_bytes = await file.read()
    if not audio_bytes:
        raise HTTPException(400, "Fichier audio vide")
    if len(audio_bytes) > 100 * 1024 * 1024:
        raise HTTPException(413, "Fichier trop grand (max 100 MB)")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        segments, info = whisper_model.transcribe(
            tmp_path,
            language=None,          # détection automatique de la langue
            task="transcribe",
            beam_size=5,
            temperature=0,
            vad_filter=False,
            condition_on_previous_text=False,
        )
        raw_text = "".join(seg.text for seg in segments).strip()
        lang = normalize_lang(info.language)
        return raw_text, lang

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)


# ─────────────────────────────────────────────────────────────
# GET /health
# ─────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {
        "status": "ok",
        "whisper": WHISPER_MODEL_SIZE,
        "ner": "hybrid (BERT + spaCy)",
    }


# ─────────────────────────────────────────────────────────────
# POST /transcribe  — point d'entrée principal
# ─────────────────────────────────────────────────────────────
@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...)):
    """
    Reçoit un fichier audio, retourne :
    {
      "text":           "phrase brute",
      "language":       "fr" | "ar" | "en" | "tn",
      "intent":         "taxi_booking" | "search",

      // Si intent == "search" :
      "search_query":   "phrase pour moteur de recherche",

      // Si intent == "taxi_booking" :
      "destination":    "Tunis" | null,
      "departure":      "Sfax" | "current_location" | null,
      "date":           "demain" | null,
      "time":           "08:00" | null,
      "missing_fields": ["date", "time"],
      "next_question":  { "field": "date", "question": "Quelle date ?" },
      "confirmation":   "Taxi de … | null
    }
    """
    try:
        raw_text, lang = await _transcribe_file(file)
        logger.info("Whisper: lang=%s | '%s'", lang, raw_text[:80])

        intent = detect_intent(raw_text, lang)
        logger.info("Intent: %s", intent)

        response: dict = {
            "text":     raw_text,
            "language": lang,
            "intent":   intent,
        }

        if intent == "search":
            response["search_query"] = raw_text.strip()
        else:
            entities = extract_entities(raw_text)
            response.update({
                "destination":   entities.get("destination"),
                "departure":     entities.get("departure"),
                "date":          entities.get("date"),
                "time":          entities.get("time"),
                "missing_fields": entities.get("missing_fields", []),
                "next_question": build_next_question(entities.get("missing_fields", []), lang),
                "confirmation":  build_confirmation(entities, lang),
            })

        logger.info("Response: %s", response)
        return JSONResponse(content=response)

    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Pipeline error")
        raise HTTPException(500, str(exc))


# ─────────────────────────────────────────────────────────────
# POST /answer  — réponse vocale pour un champ manquant
# ─────────────────────────────────────────────────────────────
@app.post("/answer")
async def answer_missing_field(
    file: UploadFile = File(...),
    field: str       = "destination",   # champ attendu (query param)
    language: str    = "fr",
    # Contexte déjà collecté (envoyé par le frontend comme query params)
    destination: Optional[str] = None,
    departure:   Optional[str] = None,
    date:        Optional[str] = None,
    time:        Optional[str] = None,
):
    """
    L'utilisateur répond vocalement à une question sur un champ manquant.
    On transcrit + on extrait le champ attendu via le pipeline hybride.
    On fusionne avec le contexte existant et on retourne le même format
    que /transcribe (intent=taxi_booking).
    """
    try:
        raw_text, detected_lang = await _transcribe_file(file)
        logger.info("Answer for field=%s: '%s'", field, raw_text)

        # On privilégie la langue envoyée par le frontend (déjà connue)
        lang = language[:2].lower() if language else detected_lang

        # Extraction du champ attendu via le pipeline hybride
        entities = extract_entities(raw_text)

        # Valeur du champ attendu :
        # 1. Ce que le NER a trouvé pour ce champ
        # 2. Sinon, tout le texte transcrit (fallback)
        value = entities.get(field) or raw_text.strip()

        # Fusion avec le contexte existant (priorité : contexte déjà connu)
        merged = {
            "destination": destination or entities.get("destination"),
            "departure":   departure   or entities.get("departure") or DEFAULT_DEPARTURE,
            "date":        date        or entities.get("date"),
            "time":        time        or entities.get("time"),
        }
        # Forcer la valeur du champ qui vient d'être répondu
        merged[field] = value

        merged["missing_fields"] = [
            f for f in ["destination", "departure", "date", "time"]
            if not merged.get(f)
        ]

        return JSONResponse(content={
            "text":           raw_text,
            "language":       lang,
            "intent":         "taxi_booking",
            "destination":    merged["destination"],
            "departure":      merged["departure"],
            "date":           merged["date"],
            "time":           merged["time"],
            "missing_fields": merged["missing_fields"],
            "next_question":  build_next_question(merged["missing_fields"], lang),
            "confirmation":   build_confirmation(merged, lang),
        })

    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Answer error")
        raise HTTPException(500, str(exc))


# ─────────────────────────────────────────────────────────────
# POST /dialog  — texte direct (debug / test sans audio)
# ─────────────────────────────────────────────────────────────
class DialogPayload(BaseModel):
    text:     str
    language: str = "fr"


@app.post("/dialog")
async def dialog_text(payload: DialogPayload):
    """
    Endpoint de test : envoyer du texte directement sans audio.
    Utile pour déboguer le NER et la détection d'intent.
    """
    text = payload.text.strip()
    if not text:
        raise HTTPException(400, "Le champ 'text' est requis")

    lang   = payload.language[:2].lower()
    intent = detect_intent(text, lang)

    if intent == "search":
        return JSONResponse({
            "text":         text,
            "language":     lang,
            "intent":       "search",
            "search_query": text,
        })

    entities = extract_entities(text)
    return JSONResponse({
        "text":           text,
        "language":       lang,
        "intent":         "taxi_booking",
        "destination":    entities.get("destination"),
        "departure":      entities.get("departure"),
        "date":           entities.get("date"),
        "time":           entities.get("time"),
        "missing_fields": entities.get("missing_fields", []),
        "next_question":  build_next_question(entities.get("missing_fields", []), lang),
        "confirmation":   build_confirmation(entities, lang),
    })


# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)