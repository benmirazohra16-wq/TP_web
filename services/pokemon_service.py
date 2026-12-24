from repositories.pokemon_repository import (
    get_pokemon_by_number,
    create_pokemon,
    get_type_by_name,
    create_type,
    create_evolutions,
    count_pokemons,
    count_pokemons_by_type,
    get_tallest_pokemon,
    get_heaviest_pokemon,
    get_highest_number_pokemon,
    get_previous_evolution_number,
    get_next_evolution_numbers,
    get_attack_by_id,
    create_attack,
    link_pokemon_attack,
    get_attacks_by_pokemon,
    get_pokemons_by_attack,
    create_ball,
    get_all_balls,
)
from clients.pokeapi import (
    get_pokemon_from_api,
    get_pokemon_species_from_api,
    get_type_from_api,
    get_evolution_chain_from_api,
    get_move_from_api,
    get_item_from_api,
    get_item_category_from_api,
)
from fastapi import HTTPException


def translate_type(type_name: str) -> str:
    # 1. Vérifier si le type existe déjà en base
    existing_type = get_type_by_name(type_name)
    if existing_type is not None:
        return existing_type["name_fr"]

    # 2. Sinon, récupérer le type depuis PokéAPI
    type_data = get_type_from_api(type_name)
    if type_data is None:
        return type_name  # valeur de secours

    type_fr = type_name
    for entry in type_data["names"]:
        if entry["language"]["name"] == "fr":
            type_fr = entry["name"]
            break

    # 3. Enregistrer le type en base pour les prochains scans
    create_type(
        {
            "id": type_data["id"],
            "name": type_name,
            "name_fr": type_fr,
        }
    )

    return type_fr


def scan_pokemon(number: int):
    if number > 151 or number < 1:  # géné 1
        raise HTTPException(status_code=404, detail="Pokémon non trouvé")

    if get_pokemon_by_number(number) is not None:  # déjà enregistré
        raise HTTPException(status_code=404, detail="Pokémon déjà enregistré")

    data = get_pokemon_from_api(number)
    species = get_pokemon_species_from_api(number)

    if data is None or species is None:
        raise HTTPException(status_code=502, detail="PokéAPI indisponible")

    # Traduction des types avec cache SQLite
    types = []
    for t in data["types"]:
        type_name = t["type"]["name"]
        types.append(translate_type(type_name))

    # Nom français du Pokémon
    name_fr = data["name"]
    for entry in species["names"]:
        if entry["language"]["name"] == "fr":
            name_fr = entry["name"]
            break

    # Évolution précédente (uniquement Gen 1 : <= 151)
    evolves_from_number = None
    if species["evolves_from_species"] is not None:
        url_parent = species["evolves_from_species"]["url"]
        parent_number = int(url_parent.split("/")[6])
        if parent_number <= 151:
            evolves_from_number = parent_number

    pokemon_data = {
        "number": data["id"],
        "name": data["name"],
        "name_fr": name_fr,
        "types": types,
        "image_url": data["sprites"]["front_default"],
        "height": data["height"] * 10,
        "weight": data["weight"] * 100,
        "evolves_from_number": evolves_from_number,
    }

    # Attaques du Pokémon
    save_pokemon_attacks(data["id"], data["moves"])

    # Chaîne d'évolution complète (relations enregistrées dans la table pivot)
    chain_url = (species.get("evolution_chain") or {}).get("url")
    if chain_url is not None:
        chain = get_evolution_chain_from_api(chain_url)
        if chain is None:
            raise HTTPException(status_code=502, detail="PokéAPI indisponible")
        create_evolutions(extract_evolution_relations(chain["chain"]))

    return create_pokemon(pokemon_data)


# ---------------------------------------------------------------------------
# 20. Évolutions
# ---------------------------------------------------------------------------
def species_number_from_url(url: str) -> int:
    # ex : https://pokeapi.co/api/v2/pokemon-species/1/ -> 1
    return int(url.rstrip("/").split("/")[-1])


def extract_evolution_relations(node: dict) -> list[tuple[int, int]]:
    """Parcourt récursivement la chaîne PokéAPI et renvoie les couples
    (from_number, to_number), limités à la génération 1 (<= 151)."""
    relations = []
    from_number = species_number_from_url(node["species"]["url"])

    for child in node["evolves_to"]:
        to_number = species_number_from_url(child["species"]["url"])
        if from_number <= 151 and to_number <= 151:
            relations.append((from_number, to_number))
        relations.extend(extract_evolution_relations(child))

    return relations


def build_evolution_tree(number: int) -> dict:
    pokemon = get_pokemon_by_number(number)
    return {
        "number": number,
        "name": pokemon["name_fr"] if pokemon is not None else "?",
        "evolutions": [
            build_evolution_tree(next_number)
            for next_number in get_next_evolution_numbers(number)
        ],
    }


def get_evolution_chain(number: int) -> dict:
    if get_pokemon_by_number(number) is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")

    # Remonter jusqu'au premier Pokémon de la chaîne
    root = number
    seen = {root}
    while True:
        previous = get_previous_evolution_number(root)
        if previous is None or previous in seen:
            break
        root = previous
        seen.add(root)

    return build_evolution_tree(root)


# ---------------------------------------------------------------------------
# 18. Statistiques
# ---------------------------------------------------------------------------
def get_overview_stats() -> dict:
    discovered = count_pokemons()
    return {
        "discovered": discovered,
        "remaining": 151 - discovered,
        "completion_percentage": round(discovered / 151 * 100, 1),
    }


def get_type_stats() -> dict:
    return count_pokemons_by_type()


def get_records() -> dict:
    tallest = get_tallest_pokemon()
    heaviest = get_heaviest_pokemon()
    highest = get_highest_number_pokemon()
    return {
        "tallest": tallest,
        "heaviest": heaviest,
        "highest_number": highest,
    }


# ---------------------------------------------------------------------------
# Attaques
# ---------------------------------------------------------------------------
def save_attack(move_name: str, move_url: str):
    attack_id = int(move_url.rstrip("/").split("/")[-1])

    # Cache SQLite : si l'attaque existe déjà, pas d'appel à PokéAPI
    if get_attack_by_id(attack_id) is not None:
        return attack_id

    data = get_move_from_api(move_name)
    if data is None:
        return None

    name_fr = move_name
    for entry in data["names"]:
        if entry["language"]["name"] == "fr":
            name_fr = entry["name"]
            break

    create_attack(
        {
            "id": data["id"],
            "name": data["name"],
            "name_fr": name_fr,
            "type": translate_type(data["type"]["name"]),
            "power": data["power"],
            "accuracy": data["accuracy"],
            "pp": data["pp"],
        }
    )
    return data["id"]


def save_pokemon_attacks(number: int, moves: list):
    for entry in moves:
        attack_id = save_attack(entry["move"]["name"], entry["move"]["url"])
        if attack_id is not None:
            link_pokemon_attack(number, attack_id)


def get_pokemon_attacks(number: int):
    if get_pokemon_by_number(number) is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")
    return get_attacks_by_pokemon(number)


def get_pokemons_with_attack(attack_id: int):
    if get_attack_by_id(attack_id) is None:
        raise HTTPException(status_code=404, detail="Attaque non trouvée")
    return get_pokemons_by_attack(attack_id)


# ---------------------------------------------------------------------------
# 22. Balls
# ---------------------------------------------------------------------------
LAST_GEN1_BALL_ID = 5  # Master, Ultra, Great, Poké et Safari Ball


def scan_balls():
    # La Poké Ball donne l'URL de la catégorie qui regroupe les Balls
    poke_ball = get_item_from_api("poke-ball")
    if poke_ball is None:
        raise HTTPException(status_code=502, detail="PokéAPI indisponible")

    category = get_item_category_from_api(poke_ball["category"]["url"])
    if category is None:
        raise HTTPException(status_code=502, detail="PokéAPI indisponible")

    balls = []
    for item in category["items"]:
        item_id = int(item["url"].rstrip("/").split("/")[-1])
        if item_id > LAST_GEN1_BALL_ID:
            continue

        data = get_item_from_api(item["url"])
        if data is None:
            raise HTTPException(status_code=502, detail="PokéAPI indisponible")
        balls.append(normalize_ball(data))

    for ball in balls:
        create_ball(ball)

    return get_all_balls()


def normalize_ball(data: dict) -> dict:
    name_fr = data["name"]
    for entry in data["names"]:
        if entry["language"]["name"] == "fr":
            name_fr = entry["name"]
            break

    purchase_price = 0
    sell_price = 0
    for price in data["prices"]:
        if price["version_group"]["name"] == "red-blue":
            purchase_price = price["purchase_price"] or 0
            sell_price = price["sell_price"] or 0
            break

    return {
        "id": data["id"],
        "name": data["name"],
        "name_fr": name_fr,
        "purchase_price": purchase_price,
        "sell_price": sell_price,
    }
