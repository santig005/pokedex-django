from concurrent.futures import ThreadPoolExecutor

import requests
from django.core.cache import cache

API_URL = "https://pokeapi.co/api/v2/pokemon/{}"
POKEMON_IDS = range(1, 51)
TIMEOUT = 5  # segundos, por petición
MAX_WORKERS = 5  # PokeAPI es un servicio público y gratuito: concurrencia moderada
CACHE_KEY = "pokemon_data"
CACHE_SECONDS = 60 * 60 * 24


class PokeAPIError(Exception):
    """PokeAPI no respondió o respondió con un error."""


def fetch_one(session, pokemon_id):
    # Hacer una petición GET a la API de Pokemon
    response = session.get(API_URL.format(pokemon_id), timeout=TIMEOUT)
    response.raise_for_status()
    data = response.json()
    return {
        "id": data["id"],
        "name": data["name"],
        "types": [t["type"]["name"] for t in data["types"]],
        "height": data["height"],
        "weight": data["weight"],
        "reversed_name": data["name"][::-1],  # Nombre invertido
    }


def fetch_pokemon_data():
    """Devuelve los 50 Pokemon, desde la caché si ya se habían descargado.

    Si falla alguna petición lanza PokeAPIError y no guarda nada en caché, para
    no mostrar tablas incompletas como si fueran correctas.
    """
    pokemon_list = cache.get(CACHE_KEY)
    if pokemon_list is None:
        try:
            with requests.Session() as session, ThreadPoolExecutor(MAX_WORKERS) as pool:
                # map() conserva el orden y cancela lo pendiente al primer error
                pokemon_list = list(pool.map(lambda i: fetch_one(session, i), POKEMON_IDS))
        except requests.RequestException as error:
            raise PokeAPIError(str(error)) from error
        cache.set(CACHE_KEY, pokemon_list, CACHE_SECONDS)
    return pokemon_list
