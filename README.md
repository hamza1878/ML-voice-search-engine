# MOVIROO — NER Pipeline

Extraction d'entités nommées pour les requêtes de taxi multilingues.

**Langues** : Tunisien (TN) · Français (FR) · Anglais (EN) · Arabe (AR)  
**Entités** : `DESTINATION` · `DEPARTURE` · `DATE` · `TIME`

---

## Structure du projet

```
moviroo/
├── config/
│   ├── pools.py           # Listes de valeurs (destinations, dates, heures…)
│   ├── templates.py       # Templates de phrases par langue
│   └── normalization.py   # normalize_date / normalize_time / normalize_location
│
├── data/
│   ├── train_data.py      # 80 exemples annotés (TN/FR/EN/AR)
│   ├── augmented.json     # Généré par augment.py --export
│   ├── augmented.csv      # Idem en CSV
│   └── augmented_spacy.json
│
├── models/
│   ├── spacy/             # Modèle spaCy entraîné
│   └── bert/              # Modèle BERT fine-tuné
│
├── scripts/
│   ├── augment.py         # Génération de données synthétiques
│   ├── train_spacy.py     # Entraînement spaCy NER
│   └── train_bert.py      # Fine-tuning BERT NER
│
└── README.md
```

## Installation

```bash
pip install spacy
pip install transformers datasets seqeval torch accelerate  # pour BERT
```

## Commandes

```bash
# Augmenter et exporter
python scripts/augment.py --n 500 --export

# Entraîner spaCy (+ augmentation)
python scripts/train_spacy.py --augment 300 --iter 200

# Entraîner BERT
python scripts/train_bert.py --augment 500 --epochs 15

# Mode interactif
python scripts/train_spacy.py --interactive
```

## Dataset

| Langue | Exemples | Templates |
|--------|----------|-----------|
| TN | 25 | 12 |
| FR | 20 | 12 |
| EN | 20 | 12 |
| AR | 15 | 6 |
| **Total** | **80** | **42** |

## Performance attendue

| Modèle | Données | F1 |
|--------|---------|----|
| spaCy | 80 | ~0.78 |
| spaCy | 500+ | ~0.85 |
| BERT | 80 | ~0.82 |
| BERT | 500+ | ~0.92 |
