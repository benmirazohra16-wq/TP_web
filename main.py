from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from schemas.pokemon import Pokemon
from services.pokemon_service import (
    scan_pokemon,
    get_records,
    search,
    get_evolution_chain,
)
from schemas.pokemon import Overview, FilterParams, SearchResponse, EvolutionNode
from repositories.pokemon_repository import (
    get_pokemon_by_number,
    get_all_pokemons,
    get_max_number_pokemon,
    get_type_number_pokemon,
)
from core.security import verify_token
from typing import Optional

from typing import Annotated, Literal

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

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


@app.get("/stats", response_model=Overview)
def get_pokemons():
    return get_max_number_pokemon()


@app.get("/stats/types", response_model=dict[str, int])
def get_pokemons():
    return get_type_number_pokemon()


@app.get("/stats/records")
def stats_records():
    return get_records()


@app.get("/search", response_model=SearchResponse)
def search_pokemon(filter_query: Annotated[FilterParams, Query()]):
    return search(filter_query)


@app.get("/pokemons/{number}/evolutions", response_model=EvolutionNode)
def get_evolutions(number: int):
    return get_evolution_chain(number)
