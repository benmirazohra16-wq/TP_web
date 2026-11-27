# Pokédex API (Génération 1)

Une API REST développée avec FastAPI et SQLite qui permet de scanner, enregistrer et consulter les 151 premiers Pokémon en français via l'API externe PokéAPI.

## Fonctionnalités

- **Scan de Pokémon** : Récupération des données depuis PokéAPI (nom français, types traduits et mis en cache en base, taille en cm, poids en g, image et pré-évolution).
- **Consultation** : Affichage de la liste complète des Pokémon enregistrés ou recherche individuelle par numéro.
- **Statistiques** :
  - Avancement global du Pokédex sur les 151 Pokémon de la première génération.
  - Nombre de Pokémon enregistrés par type.
  - Records (comme le Pokémon le plus lourd).
- **Sécurité** : La route de scan est protégée par un système de token.

## Technologies utilisées

- Python 3.10+
- FastAPI
- SQLite
- Pydantic
- Requests

## Architecture du projet

```text
├── clients/
│   └── pokeapi.py            # Requêtes vers l'API externe PokéAPI
├── core/
│   └── security.py           # Vérification du token d'authentification
├── db/
│   ├── create_database.py    # Script de création des tables SQLite
│   └── database.py           # Connexion à la base de données
├── repositories/
│   └── pokemon_repository.py # Requêtes SQL (lecture, insertion, stats)
├── schemas/
│   └── pokemon.py            # Modèles de données Pydantic
├── services/
│   └── pokemon_service.py    # Logique métier (scan et traduction)
├── main.py                   # Point d'entrée de l'application et routes
└── pokedex.db                # Base SQLite générée à l'initialisation
```

## Installation et lancement

### 1. Cloner le dépôt
```bash
git clone https://github.com/TON_PSEUDO/NOM_DU_REPO.git
cd NOM_DU_REPO
```

### 2. Configurer l'environnement virtuel
```bash
python -m venv venv

# Sous Windows :
venv\Scripts\activate

# Sous Mac/Linux :
source venv/bin/activate

pip install fastapi uvicorn requests pydantic
```

### 3. Créer la base de données
Il faut lancer le script d'initialisation une première fois avant de démarrer le serveur :
```bash
python db/create_database.py
```

### 4. Démarrer l'API
```bash
uvicorn main:app --reload
```
Le serveur tourne ensuite sur `http://127.0.0.1:8000`.  
Tu peux tester les routes directement via l'interface Swagger sur `http://127.0.0.1:8000/docs`.

## Routes disponibles

| Méthode | Route | Description | Auth requise |
| :--- | :--- | :--- | :---: |
| `GET` | `/health` | Vérifie l'état du serveur | Non |
| `GET` | `/pokemons` | Liste tous les Pokémon enregistrés | Non |
| `GET` | `/pokemons/{number}` | Affiche les détails d'un Pokémon | Non |
| `GET` | `/pokemons/{number}/scan` | Scanne et enregistre un Pokémon (1 à 151) | Oui |
| `GET` | `/stats` | Donne le taux de complétion du Pokédex | Non |
| `GET` | `/stats/types` | Compte le nombre de Pokémon par type | Non |
| `GET` | `/stats/records` | Affiche les records (poids max, etc.) | Non |