# API Pokédex — FastAPI & SQLite

Ce projet est une API développée avec **FastAPI** permettant de scanner des Pokémon via l'API publique **PokéAPI**, de récupérer leurs informations principales et de les stocker localement dans une base de données **SQLite**.

---

## Architecture du projet

Le code est organisé de manière modulaire pour séparer les responsabilités (routes, accès aux données, appels externes) :

* `main.py` : Point d'entrée de l'application FastAPI. Définit les endpoints et gère les codes d'erreur HTTP.
* `create_database.py` : Script d'initialisation permettant de créer le fichier `pokedex.db` et la table `pokemon`.
* `db/database.py` : Gère la connexion à la base de données SQLite (`pokedex.db`).
* `repositories/pokemon_repository.py` : Contient les requêtes SQL pour vérifier si un Pokémon existe déjà en base et pour l'y enregistrer.
* `clients/pokeapi.py` : Gère les appels HTTP vers `https://pokeapi.co/api/v2` ainsi que les erreurs réseau ou les Pokémon introuvables.
* `schema/pokemon.py` : Définit le modèle de validation Pydantic (`Pokedex`) utilisé pour structurer les réponses de l'API.
* `requirements.txt` : Liste l'ensemble des dépendances Python nécessaires au projet.

---

## Installation et lancement

### 1. Installer les dépendances
Assurez-vous d'avoir Python installé, puis installez les paquets requis :
```bash
pip install -r requirements.txt
```

### 2. Initialiser la base de données
Avant le premier lancement, exécutez le script de création de la base de données :
```bash
python create_database.py
```
*(Cela génère le fichier `pokedex.db` à la racine du projet.)*

### 3. Démarrer le serveur
Lancez l'API en mode développement :
```bash
fastapi dev main.py
```
La documentation interactive (Swagger UI) est ensuite accessible à l'adresse : **http://127.0.0.1:8000/docs**

---

## Endpoints disponibles

### `GET /health`
Permet de vérifier rapidement que l'API fonctionne correctement.
* **Réponse (`200 OK`) :** `{"status": "ok"}`

### `GET /pokemon-species/{number}/scan`
Récupère les données d'un Pokémon à partir de son numéro national (`number`) via PokéAPI, les formate (conversion de la taille en cm et du poids en grammes) et les enregistre dans le Pokédex local.

* **Codes de retour :**
  * `200 OK` : Le Pokémon a été récupéré avec succès.
  * `404 Not Found` : Aucun Pokémon ne correspond à ce numéro dans PokéAPI.
  * `409 Conflict` : Ce Pokémon est déjà enregistré dans la base de données locale.
  * `502 Bad Gateway` : PokéAPI est temporairement indisponible ou injoignable.

---

## Base de données

La table `pokemon` dans `pokedex.db` stocke les champs suivants :

| Colonne | Type | Description |
| :--- | :--- | :--- |
| `number` | `INTEGER` | Clé primaire (numéro du Pokémon) |
| `name` | `TEXT` | Nom anglais du Pokémon |
| `name_fr` | `TEXT` | Nom français (initialisé avec le nom par défaut) |
| `types` | `TEXT` | Liste des types au format JSON (ex. `["grass", "poison"]`) |
| `image_url` | `TEXT` | Lien vers le sprite officiel (`front_default`) |
| `height` | `INTEGER` | Taille du Pokémon (en cm) |
| `weight` | `INTEGER` | Poids du Pokémon (en grammes) |
| `evolves_from_number` | `INTEGER` | Numéro de la pré-évolution (optionnel) |