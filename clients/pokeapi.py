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


def get_type_from_api(type_name: str):
    try:
        response = requests.get(f"{BASE_URL}/type/{type_name}")
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None


# 20. Chaîne d'évolution
def get_evolution_chain_from_api(url: str):
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None


# Attaques
def get_move_from_api(move_name: str):
    try:
        response = requests.get(f"{BASE_URL}/move/{move_name}")
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None


# Balls
def get_item_from_api(name_or_url: str):
    url = name_or_url
    if not url.startswith("http"):
        url = f"{BASE_URL}/item/{name_or_url}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None


def get_item_category_from_api(url: str):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return None
        return response.json()
    except requests.RequestException:
        return None
