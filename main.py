import requests
from fastapi import FastAPI, HTTPException
from schema.pokemon import Pokedex
from db.database import get_connection  # pas encore utilisé

app = FastAPI()

# première test
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/pokemons/{number}", response_model=Pokedex)
def get_pokemon(number: int):
    # on demande le pokémon à pokeapi si on ne la pas en stock
    response = requests.get(f"https://pokeapi.co/api/v2/pokemon/{number}")

    # numéro qui n'existe pas
    if response.status_code == 404:
        raise HTTPException(status_code=404, detail="Pokémon introuvable")

    data = response.json()

    # on garde juste le nom de chaque type
    types = []
    for t in data["types"]:
        types.append(t["type"]["name"])

    return {"number": data["id"],"name": data["name"],"name_fr": data["name"],"types": types,"image_url": data["sprites"]["front_default"],"height": data["height"] * 10,"weight": data["weight"] * 100,"evolves_from_number": None}