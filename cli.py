import requests
from pokemon import Pokemon
from game import Battle
from pokemon_api import get_pokemon_status, get_pokemon_types
from names import PokemonNames

pokedex = PokemonNames("names.csv")

while True:
    player_pokemon = input("ポケモンの名前を入力：").strip().lower()
    enemy_pokemon = input("対戦相手のポケモンの名前を入力：").strip().lower()

    player_api_name = pokedex.find(player_pokemon)
    enemy_api_name = pokedex.find(enemy_pokemon)

    if not player_api_name or not enemy_api_name:
        print("エラー：ポケモンが見つかりませんでした")
        continue

    player_status = get_pokemon_status(player_api_name)
    enemy_status = get_pokemon_status(enemy_api_name)
    player_types = get_pokemon_types(player_api_name)
    enemy_types = get_pokemon_types(enemy_api_name)

    if not player_status or not enemy_status:
        print("エラー：ポケモンのステータスを取得できませんでした")
        continue

    player_hp, player_attack = player_status
    enemy_hp, enemy_attack = enemy_status

    player = Pokemon(player_pokemon.capitalize(), player_hp, player_attack, *player_types)
    enemy = Pokemon(enemy_pokemon.capitalize(), enemy_hp, enemy_attack, *enemy_types)
    battle = Battle(player, enemy)
    battle.run()

    print(f"{player.name}の HP: {player.hp}, 攻撃力: {player.atk}")
    print(f"相手の{enemy.name}の HP: {enemy.hp}, 攻撃力: {enemy.atk}")
    break