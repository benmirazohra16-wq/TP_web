import requests

Pokeapi_URL = "https://pokeapi.co/api/v2"


class PokemonNotFoundError(Exception):
    """Non existant dans PokéAPI."""


class PokeApiUnavailableError(Exception):
    """Ne répond pas ou erreur serveur."""


def get_pokemon_from_api(number: int) -> dict:
    """Récupère les données."""
    url = f"{Pokeapi_URL}/pokemon/{number}"

    try:
        response = requests.get(url)
    except requests.RequestException as error:
        raise PokeApiUnavailableError("Pas joignable") from error

    if response.status_code == 404:
        raise PokemonNotFoundError(f"Pokémon {number} introuvable")
    if not response.ok:
        raise PokeApiUnavailableError(f"PokéAPI a répondu {response.status_code}")

    return response.json()