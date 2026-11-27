from repositories.pokemon_repository import (
    get_pokemon_by_number,
    create_pokemon,
    get_type_by_name,
    create_type,
)
from clients.pokeapi import (
    get_pokemon_from_api,
    get_pokemon_species_from_api,
    get_type_from_api,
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

    return create_pokemon(pokemon_data)
