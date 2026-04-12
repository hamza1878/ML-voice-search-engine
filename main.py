"""
MOVIROO — main.py
Point d'entrée principal du projet.

Usage:
    python main.py --mode dialog                        # dialogue interactif + TTS
    python main.py --mode dialog --model bert           # avec BERT
    python main.py --mode dialog --no-tts               # sans voix
    python main.py --mode train --model spacy           # entraîner spaCy
    python main.py --mode train --model bert            # fine-tuner BERT
    python main.py --mode train --model spacy --augment 500
    python main.py --mode augment --n 1000 --export     # générer des données
    python main.py --mode test                          # lancer les tests
"""

import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


# ─────────────────────────────────────────────────────────────
# MODES
# ─────────────────────────────────────────────────────────────

def mode_dialog(args):
    from scripts.dialog import NERModel, TTSEngine, DialogManager
    tts = TTSEngine(enabled=not args.no_tts)
    ner = NERModel(model_type=args.model)
    DialogManager(ner=ner, tts=tts).run_loop()


def mode_train(args):
    from data.train_data import TRAIN_DATA
    from scripts.augment import augment_dataset

    data = list(TRAIN_DATA)
    if args.augment > 0:
        print(f"🔄 Augmentation : +{args.augment} exemples synthétiques...")
        data = augment_dataset(data, n=args.augment)

    if args.model == "spacy":
        from scripts.train_spacy import train_spacy, evaluate
        import random
        random.seed(42)
        random.shuffle(data)
        split = int(len(data) * 0.8)
        train_set, test_set = data[:split], data[split:]
        print(f"📊 {len(train_set)} train | {len(test_set)} test")
        nlp = train_spacy(train_set, n_iter=args.iter, output_path="models/spacy")
        if test_set:
            metrics = evaluate(nlp, test_set)
            print(f"\n📈 P={metrics['precision']}  R={metrics['recall']}  F1={metrics['f1']}")

    elif args.model == "bert":
        from scripts.train_bert import train_bert
        train_bert(data, output_dir="models/bert", epochs=args.epochs)


def mode_augment(args):
    from scripts.augment import augment_dataset, export_json, export_csv, dataset_stats
    from data.train_data import TRAIN_DATA

    langs = [args.lang.upper()] if args.lang else None
    augmented = augment_dataset(TRAIN_DATA, n=args.n, langs=langs, seed=args.seed)
    dataset_stats(augmented, "Dataset augmenté")

    if args.export:
        out = ROOT / "data" / "augmented"
        out.mkdir(exist_ok=True)
        export_json(augmented, out / "augmented.json")
        export_csv(augmented,  out / "augmented.csv")
        print(f"✅  Exporté dans {out}/")


def mode_test(_args):
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v"],
        cwd=ROOT
    )
    sys.exit(result.returncode)


# ─────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="MOVIROO — NER Taxi Multilingue",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--mode",    required=True,
                   choices=["dialog", "train", "augment", "test"],
                   help="Mode d'exécution")
    p.add_argument("--model",   default="spacy",
                   choices=["spacy", "bert"],
                   help="Modèle NER (défaut: spacy)")
    p.add_argument("--augment", type=int, default=0,
                   help="Nb d'exemples synthétiques à ajouter")
    p.add_argument("--iter",    type=int, default=150,
                   help="Itérations spaCy (défaut: 150)")
    p.add_argument("--epochs",  type=int, default=10,
                   help="Époques BERT (défaut: 10)")
    p.add_argument("--n",       type=int, default=500,
                   help="Nb d'exemples pour --mode augment")
    p.add_argument("--lang",    default=None,
                   help="Langue cible pour augmentation (TN/FR/EN/AR)")
    p.add_argument("--seed",    type=int, default=42)
    p.add_argument("--export",  action="store_true",
                   help="Exporter les données augmentées")
    p.add_argument("--no-tts",  action="store_true",
                   help="Désactiver la synthèse vocale")
    return p


def main():
    parser = build_parser()
    args = parser.parse_args()

    MODES = {
        "dialog":  mode_dialog,
        "train":   mode_train,
        "augment": mode_augment,
        "test":    mode_test,
    }
    MODES[args.mode](args)


if __name__ == "__main__":
    main()