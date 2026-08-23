# Chatbot FAQ — Curriculum de l'Éducation de Base

Projet final NLP (TP10, Sujet E) — système de question-réponse sur un document long,
avec architecture RAG simple : retrieval TF-IDF + question-réponse extractive.

## Document de référence

**Curriculum de l'Éducation de Base — Langue et Communication, Étape 1**
Ministère de l'Éducation nationale du Sénégal, deuxième version (avril 2014), 393 pages.

Le document original est structuré en grilles de compétences. Une étape de **linéarisation**
recompose chaque cellule en énoncé autonome préfixé par son sous-domaine et sa rubrique
(ex. `COMMUNICATION ORALE / Langage : Palier 4 : Intégrer le vocabulaire adéquat...`).
Le contenu est strictement inchangé ; seule la mise en forme est retraitée pour être
exploitable par un modèle de QA extractive. La version linéarisée fait 176 pages.

## Architecture

```
PDF → extraction (pdfplumber) → linéarisation des tableaux (PyMuPDF)
    → chunking (1 619 passages) → TF-IDF → QA extractif → réponse + confiance + source
```

| Composant | Technologie |
|---|---|
| Extraction PDF | pdfplumber, PyMuPDF |
| Retrieval | TF-IDF + similarité cosinus (scikit-learn) |
| Modèle QA | `cmarkea/distilcamembert-base-qa` (HuggingFace) |
| Backend | FastAPI |
| Base de données | PostgreSQL (SQLAlchemy) |
| Frontends | React + Vite + Tailwind CSS |

## Structure du projet

```
chatbot-faq-tp10/
├── backend/
│   ├── app/
│   │   ├── ingestion/       # extraction, chunking, retrieval, QA, évaluation
│   │   ├── api/             # routes et schémas FastAPI
│   │   ├── database.py      # modèles SQLAlchemy (PostgreSQL)
│   │   ├── state.py         # chargement unique du pipeline au démarrage
│   │   └── main.py
│   ├── data/                # document PDF
│   └── requirements.txt
├── frontend-user/           # interface de chat (port 5173)
├── frontend-admin/          # interface d'administration (port 5174)
└── TP10_chatbot_FAQ.ipynb   # notebook d'analyse et d'évaluation
```

## Installation

### Prérequis

- Python 3.11+
- Node.js 18+
- PostgreSQL

### Base de données

```bash
psql -U postgres
CREATE DATABASE chatbot_faq;
\q
```

Créer `backend/.env` :

```
DATABASE_URL=postgresql://postgres:VOTRE_MOT_DE_PASSE@localhost:5432/chatbot_faq
```

### Backend

```bash
cd backend
python -m venv venv
source venv/Scripts/activate    # Windows (Git Bash)
# source venv/bin/activate      # Linux / macOS
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Le premier démarrage télécharge le modèle QA (~270 Mo) et charge le document.

### Interfaces

```bash
cd frontend-user && npm install && npm run dev     # http://localhost:5173
cd frontend-admin && npm install && npm run dev    # http://localhost:5174
```

## Fonctionnalités

### Interface utilisateur

- Chat avec historique de session
- Indicateur de confiance (élevée / moyenne / faible) sur chaque réponse
- Citation de la page source et affichage du passage exact utilisé

### Interface administrateur

- **Historique** — toutes les questions posées par les utilisateurs, avec statistiques globales
- **Traçabilité du traitement** — pour chaque question, le détail des trois étapes :
  1. Passages candidats retenus par le retrieval, avec leur score TF-IDF
  2. Réponse extraite par le modèle QA sur chaque candidat, avec son score
  3. Critère de sélection et candidat retenu
- **Document** — statistiques d'indexation et note méthodologique
- **Passages indexés** — exploration paginée des 1 619 passages
- **Test du pipeline** — inspection du comportement sur une question arbitraire

## Évaluation

Jeu de test : 20 paires question-réponse construites manuellement par lecture du document.

| Métrique | Résultat |
|---|---|
| Exact Match | 0.00 |
| F1 | 0.071 |

### Analyse

Une démarche de diagnostic en quatre étapes a été menée (détaillée dans le notebook) :

| Piste testée | Effet |
|---|---|
| Stop-words français | Gain marginal |
| Filtrage des passages non informatifs | Confiance améliorée (0.14 → 0.34) |
| Test oracle (bon passage fourni directement) | Aucun gain — le retrieval n'est pas seul en cause |
| Linéarisation + correction du chunking | Bug de découpage corrigé |

**Conclusion** : le facteur limitant est le désalignement lexical entre les questions en langage
naturel et le vocabulaire technique du curriculum. TF-IDF, fondé sur la correspondance exacte de
termes, ne peut pas établir ce pont sémantique.

Plusieurs réponses sont par ailleurs sémantiquement correctes tout en obtenant un Exact Match
nul, ce qui illustre la sévérité de cette métrique (ex. « mesures préventives contre les risques
d'intoxication » vs. la référence « Proposer des mesures préventives contre des risques
d'intoxication alimentaire »).

### Pistes d'amélioration

1. Remplacer TF-IDF par des embeddings sémantiques (Sentence-BERT multilingue) — piste prioritaire
2. Passer à un modèle génératif (mT5) pour les réponses recomposant plusieurs éléments
3. Élargir le jeu d'évaluation au-delà de 20 questions
4. Ajouter une métrique sémantique (BERTScore) en complément d'EM/F1

## Notebook

`TP10_chatbot_FAQ.ipynb` contient l'ensemble de la démarche : exploration du document,
prétraitement, baseline TF-IDF, modèle avancé, évaluation et analyse des erreurs.

## Auteur

Projet réalisé dans le cadre du cours NLP — Licence 3.
