from typing import Optional
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from schemas.pokemon import Pokemon, SearchResponse, Attack, Ball
from services.pokemon_service import (
    scan_pokemon,
    get_overview_stats,
    get_type_stats,
    get_records,
    get_evolution_chain,
    get_pokemon_attacks,
    get_pokemons_with_attack,
    scan_balls,
)
from repositories.pokemon_repository import (
    get_pokemon_by_number,
    get_all_pokemons,
    search_pokemons,
    get_all_balls,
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


# 18. Statistiques
@app.get("/stats")
def stats():
    return get_overview_stats()


@app.get("/stats/types")
def stats_types():
    return get_type_stats()


@app.get("/stats/records")
def stats_records():
    return get_records()


# 19. Recherche avancée
@app.get("/search", response_model=SearchResponse)
def search(
    name: Optional[str] = None,
    type: Optional[str] = None,
    min_height: Optional[int] = None,
    max_height: Optional[int] = None,
    min_weight: Optional[float] = None,
    max_weight: Optional[float] = None,
):
    results = search_pokemons(
        name=name,
        type=type,
        min_height=min_height,
        max_height=max_height,
        min_weight=min_weight,
        max_weight=max_weight,
    )
    return {"count": len(results), "results": results}


# 20. Évolutions
@app.get("/pokemons/{number}/evolutions")
def evolutions(number: int):
    return get_evolution_chain(number)


# Attaques
@app.get("/pokemons/{number}/attacks", response_model=list[Attack])
def attacks(number: int):
    return get_pokemon_attacks(number)


@app.get("/attacks/{attack_id}/pokemons", response_model=list[Pokemon])
def pokemons_with_attack(attack_id: int):
    return get_pokemons_with_attack(attack_id)


# 22. Balls
@app.get("/balls/scan", response_model=list[Ball])
def balls_scan():
    return scan_balls()


@app.get("/balls", response_model=list[Ball])
def balls():
    return get_all_balls()
