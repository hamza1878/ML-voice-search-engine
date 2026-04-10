"""
╔══════════════════════════════════════════════════════════════╗
║      MOVIROO — Augmentation du Dataset                       ║
║  Génère des variantes automatiques depuis les templates      ║
╚══════════════════════════════════════════════════════════════╝

Usage:
    python scripts/augment.py              # stats + 5 exemples
    python scripts/augment.py --n 500      # 500 exemples
    python scripts/augment.py --export     # → data/augmented.json
    python scripts/augment.py --lang FR    # seulement le français
    python scripts/augment.py --validate   # valide le dataset de base
"""

import re
import sys
import json
import random
import argparse
from pathlib import Path

# Chemin racine du projet
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.pools import DESTINATIONS, DEPARTURES, DATES, TIMES, LANGUAGES
from config.templates import TEMPLATES
from data.train_data import TRAIN_DATA


# ─────────────────────────────────────────────────────────────
# GÉNÉRATION
# ─────────────────────────────────────────────────────────────

def generate_example(template: str, fields: list, lang: str) -> tuple | None:
    values = {}

    # 1️⃣ توليد القيم الأولية
    if any(f == "dep" for f, _ in fields):
        values["dep"] = random.choice(DEPARTURES.get(lang, DEPARTURES["EN"]))

    if any(f == "dest" for f, _ in fields):
        values["dest"] = random.choice(DESTINATIONS.get(lang, DESTINATIONS["EN"]))

    if any(f == "date" for f, _ in fields):
        values["date"] = random.choice(DATES.get(lang, DATES["EN"]))

    if any(f == "time" for f, _ in fields):
        values["time"] = random.choice(TIMES.get(lang, TIMES["EN"]))

    # 2️⃣ FIX: منع dep == dest 🔥
    if "dep" in values and "dest" in values:
        if values["dep"] == values["dest"]:
            choices = [d for d in DESTINATIONS.get(lang, DESTINATIONS["EN"]) if d != values["dep"]]
            if choices:
                values["dest"] = random.choice(choices)

    # 3️⃣ إنشاء النص
    try:
        text = template.format(**values)
    except KeyError:
        return None

    # 4️⃣ استخراج entities
    entities = []
    for field, label in fields:
        val = values.get(field)
        if val is None:
            continue

        start = text.find(val)
        if start == -1:
            return None

        entities.append((start, start + len(val), label))

    # 5️⃣ FIX: إزالة overlap (مهم 🔥)
    seen = set()
    clean_entities = []
    for start, end, label in entities:
        if (start, end) not in seen:
            clean_entities.append((start, end, label))
            seen.add((start, end))

    return (text, {"entities": clean_entities}) if clean_entities else None

def generate_dataset(n: int = 200, langs: list = None, seed: int = 42) -> list:
    """Génère n exemples synthétiques."""
    random.seed(seed)
    langs = langs or LANGUAGES
    available = {l: TEMPLATES[l] for l in langs if l in TEMPLATES}
    lang_list = list(available.keys())

    generated, attempts = [], 0
    while len(generated) < n and attempts < n * 15:
        lang = random.choice(lang_list)
        template, fields = random.choice(available[lang])
        ex = generate_example(template, fields, lang)
        if ex:
            generated.append(ex)
        attempts += 1

    print(f"  ✓ {len(generated)} exemples générés ({attempts} tentatives)")
    return generated


def augment_dataset(base_data: list, n: int = 200, langs: list = None, seed: int = 42) -> list:
    """Combine le dataset de base avec des exemples synthétiques."""
    generated = generate_dataset(n=n, langs=langs, seed=seed)
    return base_data + generated


# ─────────────────────────────────────────────────────────────
# VALIDATION
# ─────────────────────────────────────────────────────────────

def validate_dataset(data: list, verbose: bool = True) -> tuple[list, list]:
    """Vérifie que chaque span correspond bien au texte."""
    valid, invalid = [], []
    for text, ann in data:
        ok = True
        for start, end, label in ann["entities"]:
            if end > len(text) or not text[start:end].strip():
                if verbose:
                    print(f"  ✗ [{start}:{end}] dans : {text[:55]}")
                ok = False
                break
        (valid if ok else invalid).append((text, ann))
    return valid, invalid


# ─────────────────────────────────────────────────────────────
# STATISTIQUES
# ─────────────────────────────────────────────────────────────

def dataset_stats(data: list, title: str = "Dataset") -> dict:
    label_counts = {}
    for _, ann in data:
        for _, _, label in ann["entities"]:
            label_counts[label] = label_counts.get(label, 0) + 1

    total_entities = sum(label_counts.values())
    stats = {
        "total_examples": len(data),
        "total_entities": total_entities,
        "by_label": label_counts,
    }

    print(f"\n📊 {title}")
    print(f"   Exemples : {stats['total_examples']}")
    print(f"   Entités  : {stats['total_entities']}")
    for label, count in sorted(label_counts.items()):
        bar = "█" * (count // 3)
        print(f"   {label:<15} : {count:4d}  {bar}")

    return stats


# ─────────────────────────────────────────────────────────────
# EXPORT
# ─────────────────────────────────────────────────────────────

def export_json(data: list, path: Path) -> None:
    export = [
        {
            "text": text,
            "entities": [
                {"start": s, "end": e, "label": l}
                for s, e, l in ann["entities"]
            ],
        }
        for text, ann in data
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(export, f, ensure_ascii=False, indent=2)
    print(f"\n✅  Exporté → {path}  ({len(data)} exemples)")


def export_spacy_format(data: list, path: Path) -> None:
    """Format compatible spaCy (liste de tuples sérialisés)."""
    export = [
        {"text": text, "spans": [{"start": s, "end": e, "label": l} for s, e, l in ann["entities"]]}
        for text, ann in data
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(export, f, ensure_ascii=False, indent=2)
    print(f"✅  Format spaCy → {path}")


def export_csv(data: list, path: Path) -> None:
    """Export CSV plat : text, DESTINATION, DEPARTURE, DATE, TIME."""
    import csv
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["text", "DESTINATION", "DEPARTURE", "DATE", "TIME"])
        for text, ann in data:
            row = {"DESTINATION": "", "DEPARTURE": "", "DATE": "", "TIME": ""}
            for s, e, label in ann["entities"]:
                row[label] = text[s:e]
            writer.writerow([text, row["DESTINATION"], row["DEPARTURE"], row["DATE"], row["TIME"]])
    print(f"✅  CSV → {path}")


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MOVIROO — Augmentation du dataset")
    parser.add_argument("--n",        type=int,   default=200,    help="Nombre d'exemples à générer")
    parser.add_argument("--lang",     type=str,   default=None,   help="Langue (TN/FR/EN/AR), défaut = toutes")
    parser.add_argument("--seed",     type=int,   default=42,     help="Graine aléatoire")
    parser.add_argument("--export",   action="store_true",        help="Exporter en JSON + CSV")
    parser.add_argument("--validate", action="store_true",        help="Valider le dataset de base")
    parser.add_argument("--only-synthetic", action="store_true",  help="Exporter seulement les exemples synthétiques")
    args = parser.parse_args()

    langs = [args.lang.upper()] if args.lang else None

    # Validation
    if args.validate:
        print("\n🔍 Validation du dataset de base...")
        valid, invalid = validate_dataset(TRAIN_DATA)
        print(f"   ✓ {len(valid)} valides  |  ✗ {len(invalid)} invalides")

    dataset_stats(TRAIN_DATA, "Dataset de base")

    # Génération
    print(f"\n🔄 Génération de {args.n} exemples synthétiques...")
    augmented = augment_dataset(TRAIN_DATA, n=args.n, langs=langs, seed=args.seed)
    synthetic = augmented[len(TRAIN_DATA):]

    dataset_stats(augmented, "Dataset augmenté")

    # Export
    if args.export:
        data_to_export = synthetic if args.only_synthetic else augmented
        export_json(data_to_export, ROOT / "data" / "augmented.json")
        export_csv(data_to_export,  ROOT / "data" / "augmented.csv")
        export_spacy_format(data_to_export, ROOT / "data" / "augmented_spacy.json")

    # Aperçu
    print(f"\n── Exemples synthétiques (5 aléatoires) ──")
    for text, ann in random.sample(synthetic, min(5, len(synthetic))):
        print(f"  📝 {text}")
        for s, e, l in ann["entities"]:
            print(f"       [{s}:{e}] {l:<15} → '{text[s:e]}'")
        print()
