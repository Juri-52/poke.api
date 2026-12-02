from game import Battle
from pokemon import Pokemon


# 攻撃側は「ほのお・みず」で、こうげき10。防御側は「くさ・はがね」で、HP100。
# Pokemonのhitを1回呼び、第1タイプの「ほのお」で40ダメージを与えて、残りHPが60になることを確認する。
def test_primary_type_against_two_defender_types() -> None:
    attacker = Pokemon("攻撃側", 100, 10, "fire", "water")
    defender = Pokemon("防御側", 100, 10, "grass", "steel")

    attacker.hit(defender)

    assert defender.hp == 60


# HP100・こうげき10のノーマルとゴーストのPokemonでBattleを作り、turnを1回呼ぶ。
# 両者のHPが100のままで、game_overがTrueになることを確認する。
def test_mutual_immunity_ends_battle() -> None:
    player = Pokemon("ノーマル", 100, 10, "normal")
    enemy = Pokemon("ゴースト", 100, 10, "ghost")
    battle = Battle(player, enemy)

    battle.turn()

    assert player.hp == 100
    assert enemy.hp == 100
    assert battle.game_over()
