"""
╔══════════════════════════════════════════════════════════════╗
║      MOVIROO — Entraînement spaCy NER                        ║
║   Modèle : spacy blank "xx" (multilingue)                    ║
╚══════════════════════════════════════════════════════════════╝

Usage:
    python scripts/train_spacy.py                  # entraîne + évalue
    python scripts/train_spacy.py --train          # force re-entraînement
    python scripts/train_spacy.py --interactive    # mode interactif
    python scripts/train_spacy.py --iter 200       # nb d'itérations
    python scripts/train_spacy.py --augment 500    # avec augmentation
"""

import sys
import json
import random
import warnings
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import spacy
from spacy.training import Example
from spacy.util import minibatch, compounding

from config.normalization import postprocess
from data.train_data import TRAIN_DATA
from scripts.augment import augment_dataset


# ─────────────────────────────────────────────────────────────
# ENTRAÎNEMENT
# ─────────────────────────────────────────────────────────────

def train_spacy(
    train_data: list,
    n_iter: int = 150,
    output_path: str = "models/spacy",
    dropout: float = 0.3,
) -> spacy.language.Language:

    nlp = spacy.blank("xx")
    ner = nlp.add_pipe("ner", last=True)

    for _, ann in train_data:
        for _, _, label in ann["entities"]:
            ner.add_label(label)

    examples, skipped = [], 0
    for text, ann in train_data:
        doc = nlp.make_doc(text)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                ex = Example.from_dict(doc, ann)
            examples.append(ex)
        except Exception as e:
            print(f"  ⚠ Ignoré: {text[:45]} → {e}")
            skipped += 1

    print(f"  ✓ {len(examples)} exemples valides ({skipped} ignorés)")

    optimizer = nlp.initialize(lambda: examples)
    other_pipes = [p for p in nlp.pipe_names if p != "ner"]

    print(f"\n🚀 Entraînement — {n_iter} itérations\n")
    with nlp.disable_pipes(*other_pipes):
        for i in range(n_iter):
            random.shuffle(examples)
            losses = {}
            for batch in minibatch(examples, size=compounding(2.0, 16.0, 1.001)):
                nlp.update(batch, sgd=optimizer, drop=dropout, losses=losses)
            if i % 25 == 0 or i == n_iter - 1:
                print(f"  iter {i:4d} | loss: {losses.get('ner', 0):.4f}")

    out = ROOT / output_path
    out.mkdir(parents=True, exist_ok=True)
    nlp.to_disk(out)
    print(f"\n✅  Modèle sauvegardé → {out}/")
    return nlp


# ─────────────────────────────────────────────────────────────
# ÉVALUATION
# ─────────────────────────────────────────────────────────────

def evaluate(nlp, test_data: list) -> dict:
    tp = fp = fn = 0
    for text, ann in test_data:
        doc = nlp(text)
        pred = {(e.start_char, e.end_char, e.label_) for e in doc.ents}
        true = {(s, e, l) for s, e, l in ann["entities"]}
        tp += len(pred & true)
        fp += len(pred - true)
        fn += len(true - pred)
    p = tp / (tp + fp) if tp + fp else 0
    r = tp / (tp + fn) if tp + fn else 0
    f = 2 * p * r / (p + r) if p + r else 0
    return {"precision": round(p, 3), "recall": round(r, 3), "f1": round(f, 3)}


# ─────────────────────────────────────────────────────────────
# INFÉRENCE
# ─────────────────────────────────────────────────────────────

def predict(nlp, text: str) -> dict:
    doc = nlp(text)
    raw = {"destination": None, "departure": None, "date": None, "time": None}
    for ent in doc.ents:
        field = ent.label_.lower()
        if field in raw and raw[field] is None:
            raw[field] = ent.text
    return postprocess(raw, text)


# ─────────────────────────────────────────────────────────────
# MODE INTERACTIF
# ─────────────────────────────────────────────────────────────

def interactive_loop(nlp):
    SEP = "─" * 60
    print(f"\n{SEP}\n💬  Mode interactif (q pour quitter)\n{SEP}\n")
    while True:
        try:
            ui = input("📝 > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not ui or ui.lower() in ("q", "quit", "exit"):
            break
        result = predict(nlp, ui)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        print()


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

TEST_SENTENCES = [
    "nheb nimchi il touns men hammamet ghodwa 18h",
    "nheb nemchi hammamet ghodwa 18h",
    "nemchi sfax min el-maktab el-khamis ba3d dhuhr",
    "taxi men ennasr lel lac tawwa",
    "je veux aller a tunis demain matin",
    "taxi depuis bizerte vers sfax samedi 9h",
    "reserver un taxi de la marsa vers le centre vendredi a 14h30",
    "take me to the airport tonight at 22h",
    "I need a taxi from sfax to sousse tomorrow at 8h30",
    "book a ride to monastir next monday at 7h",
    "من هنا إلى سوسة غدا في المساء",
    "احتاج تاكسي من المكتب إلى المطار غدا",
    "تاكسي إلى بنزرت يوم الأربعاء في المساء",
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MOVIROO — Entraînement spaCy NER")
    parser.add_argument("--train",       action="store_true", help="Forcer le ré-entraînement")
    parser.add_argument("--interactive", action="store_true", help="Mode interactif après entraînement")
    parser.add_argument("--model",       default="models/spacy", help="Chemin du modèle")
    parser.add_argument("--iter",        type=int, default=150,  help="Nombre d'itérations")
    parser.add_argument("--augment",     type=int, default=0,    help="Nb d'exemples synthétiques à ajouter")
    args = parser.parse_args()

    model_path = ROOT / args.model

    if model_path.exists() and not args.train:
        print(f"📦 Chargement du modèle existant : {model_path}/")
        nlp = spacy.load(model_path)
    else:
        data = list(TRAIN_DATA)
        if args.augment > 0:
            print(f"🔄 Augmentation : +{args.augment} exemples synthétiques...")
            data = augment_dataset(data, n=args.augment)

        random.seed(42)
        random.shuffle(data)
        split = int(len(data) * 0.8)
        train_set, test_set = data[:split], data[split:]
        print(f"📊 {len(train_set)} train | {len(test_set)} test")

        nlp = train_spacy(train_set, n_iter=args.iter, output_path=args.model)

        if test_set:
            metrics = evaluate(nlp, test_set)
            print(f"\n📊 P={metrics['precision']}  R={metrics['recall']}  F1={metrics['f1']}")

    print(f"\n{'─'*60}\n🧪  Inférence demo\n{'─'*60}")
    for sentence in TEST_SENTENCES:
        r = predict(nlp, sentence)
        print(f"\n📝  {sentence}")
        print(f"     dest={r['destination']}  dep={r['departure']}")
        print(f"     date={r['date']}  time={r['time']}")
        if r["missing_fields"]:
            print(f"     ⚠  manquant={r['missing_fields']}")

    if args.interactive:
        interactive_loop(nlp)
