import requests

BASE_URL = "https://pokeapi.co/api/v2"


def get_pokemon_from_api(number: int):
    try:
        response = requests.get(f"{BASE_URL}/pokemon/{number}")
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None


def get_pokemon_species_from_api(number: int):
    try:
        response = requests.get(f"{BASE_URL}/pokemon-species/{number}")
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None


def get_evolution_chain_from_api(url: str):
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None


def get_type_from_api(type_name: str):
    try:
        response = requests.get(f"{BASE_URL}/type/{type_name}")
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None
