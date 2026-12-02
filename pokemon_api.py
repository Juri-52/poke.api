import requests

def get_pokemon_status(name):
    url = f"https://pokeapi.co/api/v2/pokemon/{name}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    if response.status_code == 200:
        data = response.json()
        status = {
            stat["stat"]["name"]: stat["base_stat"]
            for stat in data["stats"]
        }
        return status["hp"], status["attack"]
    elif response.status_code == 404:
        print("エラー：存在しないポケモン")
        return None


def get_pokemon_types(name):
    url = f"https://pokeapi.co/api/v2/pokemon/{name}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
    types = sorted(data["types"], key=lambda item: item["slot"])
    first_type = types[0]["type"]["name"]
    second_type = types[1]["type"]["name"] if len(types) > 1 else None
    return first_type, second_type
