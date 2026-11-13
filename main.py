from fastapi import FastAPI, HTTPException

from clients.pokeapi import (
    PokeApiUnavailableError,
    PokemonNotFoundError,
    get_pokemon_from_api,
)
from repositories.pokemon_repository import get_pokemon_by_number, save_pokemon
from schema.pokemon import Pokedex

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/pokemon-species/{number}/scan", response_model=Pokedex)
def scan_pokemon(number: int):

    save_pokemon = get_pokemon_by_number(number)

    #if save_pokemon is not None : 
        #return pokemon
    if save_pokemon is not None : 
        print("im not here");
    
    if get_pokemon_by_number(number) is not None:
        raise HTTPException(status_code=409, detail="Pokémon déjà enregistré")

    try:
        data = get_pokemon_from_api(number)
    except PokemonNotFoundError:
        raise HTTPException(status_code=404, detail="Pokémon introuvable")
    except PokeApiUnavailableError:
        raise HTTPException(status_code=502, detail="PokéAPI indisponible")

    pokemon = {"number": data["id"],"name": data["name"],"name_fr": data["name"], "types": [t["type"]["name"] for t in data["types"]], "image_url": data["sprites"]["front_default"],"height": data["height"] * 10, "weight": data["weight"] * 100 ,"evolves_from_number": None, }
    save_pokemon = get_pokemon_by_number(number)
 
    return pokemon