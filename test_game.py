from pokemon import Pokemon
from game import Battle

def test_battle():
    player = Pokemon("Pikachu", 100, 20)
    enemy = Pokemon("Charmander", 80, 15)
    battle = Battle(player, enemy)
    battle.turn()
    assert player.hp == 85
    assert enemy.hp == 60
    assert battle.game_over() == False
    print("テスト成功")

test_battle()

def test_player_wins():
    player = Pokemon("Pikachu", 100, 20)
    enemy = Pokemon("Charmander", 20, 15)
    battle = Battle(player, enemy)
    battle.turn()
    assert player.hp == 100
    assert enemy.hp == 0
    assert battle.game_over() == True
    print("プレイヤー勝利のテスト成功")

test_player_wins()

def test_enemy_wins():
    player = Pokemon("Pikachu", 15, 20)
    enemy = Pokemon("Charmander", 100, 20)
    battle = Battle(player, enemy)
    battle.turn()
    assert player.hp == 0
    assert enemy.hp == 80
    assert battle.game_over() == True
    print("対戦相手勝利のテスト成功")

test_enemy_wins()