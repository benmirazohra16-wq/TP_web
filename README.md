# Pokédex API (Génération 1)

API REST développée avec FastAPI et SQLite. Elle permet de scanner, enregistrer et consulter les 151 premiers Pokémon en français grâce à l'API externe PokéAPI.

## Fonctionnalités

- **Scan d'un Pokémon** : récupération depuis PokéAPI du nom français, des types traduits (mis en cache en base), de la taille (cm), du poids (g), de l'image, de la pré-évolution, de la chaîne d'évolution et des attaques.
- **Consultation** : liste des Pokémon enregistrés ou détail d'un Pokémon par son numéro.
- **Évolutions** : arbre d'évolution complet d'un Pokémon, ramifications comprises (les Pokémon pas encore scannés apparaissent avec un `?`).
- **Attaques** : 4 attaques enregistrées par Pokémon (nom français, type, puissance, précision), et liste des Pokémon qui possèdent une attaque donnée.
- **Recherche** : par nom (même partiel), type, plage de taille et plage de poids.
- **Statistiques** : avancement du Pokédex, nombre de Pokémon par type, records.
- **Sécurité** : la route de scan est protégée par un jeton Bearer.

## Technologies

- Python 3.10+
- FastAPI
- SQLite
- Pydantic
- Requests

## Architecture

```text
├── clients/
│   └── pokeapi.py            # Appels vers PokéAPI
├── core/
│   └── security.py           # Vérification du jeton
├── db/
│   └── database.py           # Connexion à la base
├── repositories/
│   └── pokemon_repository.py # Requêtes SQL
├── schemas/
│   └── pokemon.py            # Modèles Pydantic
├── services/
│   └── pokemon_service.py    # Logique métier (scan, stats, évolutions, attaques)
├── backfill.py               # Ajoute attaques et évolutions aux Pokémon déjà enregistrés
├── create_database.py        # Création des tables SQLite
├── main.py                   # Application FastAPI et routes
├── pokedex.html              # Page liste (fournie)
├── pokemon_detail.html       # Page détail (fournie)
└── requirements.txt
```

## Base de données

| Table | Rôle |
| :--- | :--- |
| `pokemon` | Pokémon enregistrés (numéro, noms, types en JSON, image, taille, poids) |
| `pokemon_types` | Cache de la traduction française des types |
| `pokemon_evolutions` | Relations d'évolution directes `from_number` → `to_number` (Gen 1, sans doublons) |
| `attacks` | Attaques (nom, nom français, type, puissance, précision) |
| `pokemon_attacks` | Table pivot : quelles attaques connaît quel Pokémon |

La taille est stockée en centimètres et le poids en grammes.

## Installation

```bash
git clone https://github.com/TON_PSEUDO/NOM_DU_REPO.git
cd NOM_DU_REPO

python -m venv .venv
# Windows :
.venv\Scripts\activate
# macOS / Linux :
source .venv/bin/activate

pip install -r requirements.txt
```

Créer la base de données (depuis la racine du projet, sans risque de la relancer) :

```bash
python create_database.py
```

Si des Pokémon sont déjà enregistrés, ajouter leurs attaques et leurs évolutions (nécessite internet) :

```bash
python backfill.py
```

Lancer le serveur :

```bash
fastapi dev main.py
```

L'API tourne sur `http://127.0.0.1:8000` et la documentation interactive est sur `http://127.0.0.1:8000/docs`.

## Routes

| Méthode | Route | Description | Jeton |
| :--- | :--- | :--- | :---: |
| `GET` | `/health` | État du serveur | Non |
| `GET` | `/pokemons` | Liste des Pokémon enregistrés | Non |
| `GET` | `/pokemons/{number}` | Détail d'un Pokémon (404 s'il n'est pas enregistré) | Non |
| `GET` | `/pokemons/{number}/scan` | Scanne et enregistre un Pokémon (1 à 151), avec ses attaques et sa chaîne d'évolution | Oui |
| `GET` | `/stats` | Pokémon découverts / restants / pourcentage de complétion | Non |
| `GET` | `/stats/types` | Nombre de Pokémon par type | Non |
| `GET` | `/stats/records` | Plus grand, plus lourd, numéro le plus élevé | Non |
| `GET` | `/search` | Recherche (`name`, `type`, `min_height`, `max_height`, `min_weight`, `max_weight`) | Non |
| `GET` | `/pokemons/{number}/evolutions` | Chaîne d'évolution complète (404 si le Pokémon n'est pas enregistré) | Non |
| `GET` | `/pokemons/{number}/attacks` | Attaques d'un Pokémon enregistré | Non |
| `GET` | `/attacks/{attack_id}/pokemons` | Pokémon enregistrés possédant cette attaque | Non |

Pour le scan, il faut envoyer l'en-tête `Authorization: Bearer ENSEA2026`.

### Exemples

```text
GET /stats
GET /stats/types
GET /stats/records
GET /search?type=Eau&min_height=10&max_height=100
GET /search?name=sau&min_weight=5
GET /pokemons/1/evolutions
GET /pokemons/25/attacks
GET /attacks/13/pokemons
```

Notes sur la recherche : `min_height` et `max_height` sont en centimètres, `min_weight` et `max_weight` en kilogrammes. Tous les paramètres sont facultatifs et combinables.

Les statistiques sont calculées en SQL à partir de la base SQLite, sans appel à PokéAPI.