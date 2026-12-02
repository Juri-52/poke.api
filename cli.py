import requests
from pokemon import Pokemon
from game import Battle
from pokemon_api import get_pokemon_status, get_pokemon_types
from names import PokemonNames
from kinou_1.input_status_value import input_status_value

pokedex = PokemonNames("names.csv")

def resolve_pokemon(japanese_name, selection_prompt):
    candidates = pokedex.find_all(japanese_name)
    if not candidates:
        return None
    if len(candidates) == 1:
        return candidates[0]["api_name"]

    print(f"{japanese_name}のフォームを選択してください：")
    for index, candidate in enumerate(candidates, start=1):
        form = candidate["form"] or "通常のすがた"
        print(f"{index}. {form}")

    while True:
        choice = input(selection_prompt).strip()
        if choice.isdigit() and 1 <= int(choice) <= len(candidates):
            return candidates[int(choice) - 1]["api_name"]
        print(f"1から{len(candidates)}までの番号を入力してください")


while True:
    player_pokemon = input("ポケモンの名前を入力：").strip().lower()
    player_api_name = resolve_pokemon(player_pokemon, "プレイヤーのフォーム番号を入力：")
    if not player_api_name:
        print("エラー：ポケモンが見つかりませんでした")
        continue
    player_status = get_pokemon_status(player_api_name)
    if not player_status:
        print("エラー：ポケモンのステータスを取得できませんでした")
        continue
    player_hp, player_attack = input_status_value(player_status[0], player_status[1])
    player = Pokemon(player_pokemon.capitalize(), player_hp, player_attack)
    print(f"自分のポケモン：{player.name}　HP：{player.hp} 攻撃力：{player.atk}")

    enemy_pokemon = input("対戦相手のポケモンの名前を入力：").strip().lower()
    enemy_api_name = resolve_pokemon(enemy_pokemon, "対戦相手のフォーム番号を入力：")
    if not enemy_api_name:
        print("エラー：ポケモンが見つかりませんでした")
        continue
    enemy_status = get_pokemon_status(enemy_api_name)
    if not enemy_status:
        print("エラー：ポケモンのステータスを取得できませんでした")
        continue
    enemy_hp, enemy_attack = input_status_value(enemy_status[0], enemy_status[1])
    enemy = Pokemon(enemy_pokemon.capitalize(), enemy_hp, enemy_attack)
    print(f"対戦相手のポケモン：{enemy.name}　HP：{enemy.hp} 攻撃力：{enemy.atk}")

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