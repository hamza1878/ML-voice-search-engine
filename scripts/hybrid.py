"""
╔══════════════════════════════════════════════════════════════╗
║              MOVIROO — HYBRID NER (BERT + spaCy)             ║
║      Fusion intelligente pour résultats précis & complets    ║
╚══════════════════════════════════════════════════════════════╝

Usage:
    python scripts/hybrid.py
"""

import sys
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# ─────────────────────────────────────────────────────────────
# IMPORTS
# ─────────────────────────────────────────────────────────────

from scripts.train_bert import predict_bert
from scripts.train_spacy import predict as predict_spacy
from config.normalization import postprocess

import spacy


# ─────────────────────────────────────────────────────────────
# LOAD MODELS
# ─────────────────────────────────────────────────────────────

SPACY_MODEL_PATH = ROOT / "models/spacy"
BERT_MODEL_PATH  = "models/bert"

print("📦 Loading models...")

try:
    nlp = spacy.load(SPACY_MODEL_PATH)
except Exception as e:
    raise RuntimeError("❌ spaCy model not found. Train it first.")

# ─────────────────────────────────────────────────────────────
# UTILS
# ─────────────────────────────────────────────────────────────

FIELDS = ["destination", "departure", "date", "time"]


def clean_text(text: str) -> str:
    return text.lower().strip()


def choose_best(val1, val2):
    """
    Choisir la meilleure valeur entre BERT et spaCy
    """
    if val1 and val2:
        # prend la plus longue (souvent plus précise)
        return max([val1, val2], key=len)
    return val1 or val2


# ─────────────────────────────────────────────────────────────
# HYBRID PREDICTION
# ─────────────────────────────────────────────────────────────

def hybrid_predict(text: str) -> dict:
    text = clean_text(text)

    # 🔮 Predictions
    bert_res  = predict_bert(text, model_path=BERT_MODEL_PATH)
    spacy_res = predict_spacy(nlp, text)

    final = {}

    for field in FIELDS:
        b = bert_res.get(field)
        s = spacy_res.get(field)

        # 🎯 Strategy:
        # 1. priorité à BERT
        # 2. fallback spaCy
        # 3. si les deux existent → choisir le meilleur
        if b and s:
            final[field] = choose_best(b, s)
        elif b:
            final[field] = b
        else:
            final[field] = s

    # 🧠 Post-processing final
    final = postprocess(final, text)

    return final


# ─────────────────────────────────────────────────────────────
# TEST
# ─────────────────────────────────────────────────────────────

TEST_SENTENCES = [
    "taxi men sfax lel lac ghodwa 18h",
    "je veux aller a tunis demain matin",
    "take me to the airport tonight at 22h",
    "من هنا إلى سوسة غدا في المساء",
]

if __name__ == "__main__":
    print("\n🚀 HYBRID NER (spaCy + BERT)")
    print("💬 Write a sentence (q to quit)\n")

    while True:
        try:
            text = input("📝 > ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not text or text.lower() in ["q", "quit", "exit"]:
            break

        result = hybrid_predict(text)

        print(json.dumps(result, ensure_ascii=False, indent=2))
        print("-" * 50)