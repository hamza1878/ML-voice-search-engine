# 🚕 MOVIROO — NER Multilingue pour Réservation de Taxi

Extraction d'entités nommées (NER) pour les demandes de taxi en **Tunisien / Français / Anglais / Arabe**.

## Structure du projet

```
moviroo/
├── config/
│   ├── normalization.py     # Maps + fonctions de normalisation
│   ├── pools.py             # Listes de valeurs par langue
│   └── templates.py         # Templates de phrases pour augmentation
│
├── data/
│   ├── train_data.py        # Dataset de base annoté
│   └── augmented/           # Données générées (gitignored)
│
├── scripts/
│   ├── augment.py           # Génération de données synthétiques
│   ├── train_spacy.py       # Entraînement modèle spaCy
│   ├── train_bert.py        # Fine-tuning BERT multilingue
│   ├── hybrid.py            # Fusion BERT + spaCy
│   └── dialog.py            # ← NOUVEAU : dialogue + TTS multilingue
│
├── models/
│   ├── spacy/               # Modèle spaCy sauvegardé
│   └── bert/                # Modèle BERT fine-tuné
│
├── tests/
│   └── test_pipeline.py     # Tests unitaires
│
├── main.py                  # Point d'entrée principal
└── requirements.txt
```

## Champs extraits

| Champ         | Exemple TN         | Exemple FR          | Exemple EN            | Exemple AR          |
|---------------|--------------------|---------------------|-----------------------|---------------------|
| DESTINATION   | hammamet           | l'aéroport          | the airport           | المطار              |
| DEPARTURE     | beit               | mon bureau          | home                  | المكتب              |
| DATE          | ghodwa             | demain              | tomorrow              | غدا                 |
| TIME          | 18h / 3achiya      | 14h30 / soir        | 8h / morning          | المساء              |

## Installation

```bash
pip install -r requirements.txt
python -m spacy download xx_ent_wiki_sm   # optionnel
```

## Utilisation rapide

```bash
# Entraîner spaCy
python scripts/train_spacy.py --augment 500

# Entraîner BERT
python scripts/train_bert.py --augment 500 --epochs 10

# Mode dialogue interactif (avec voix)
python scripts/dialog.py

# Lancer depuis main.py
python main.py --mode dialog
python main.py --mode train --model spacy --augment 300
```