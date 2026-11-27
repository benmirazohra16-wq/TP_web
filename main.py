from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from schemas.pokemon import Pokemon
from services.pokemon_service import scan_pokemon
from schemas.pokemon import Overview
from repositories.pokemon_repository import (
    get_pokemon_by_number,
    get_all_pokemons,
    get_max_number_pokemon,
    get_type_number_pokemon,
    get_records_pokemon,
)
from core.security import verify_token

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/stats", response_model=Overview)
def get_pokemons():
    return get_max_number_pokemon()


@app.get("/stats/types", response_model=dict[str, int])
def get_pokemons():
    return get_type_number_pokemon()


@app.get("/stats/records", response_model=dict[str, int])
def get_pokemons():
    return get_records_pokemon()


@app.get("/pokemons", response_model=list[Pokemon])
def get_pokemons():
    return get_all_pokemons()


@app.get(
    "/pokemons/{number}/scan",
    response_model=Pokemon,
    dependencies=[Depends(verify_token)],
)
def scan(number: int):
    return scan_pokemon(number)


@app.get("/pokemons/{number}", response_model=Pokemon)
def get_pokemon(number: int):
    pokemon = get_pokemon_by_number(number)
    if pokemon is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré")
    return pokemon
