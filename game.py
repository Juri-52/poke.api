class Battle:
    def __init__(self, player, enemy):
        self.player = player
        self.enemy = enemy
        self.draw = False

    def game_over(self):
        return self.player.hp == 0 or self.enemy.hp == 0 or self.draw

    def turn(self):
        if self.game_over():
            return "対戦終了"
        player_hp = self.player.hp
        enemy_hp = self.enemy.hp
        self.player.hit(self.enemy)
        if self.enemy.hp == 0:
            return f"相手の {self.enemy.name}は 倒れた！"
        self.enemy.hit(self.player)
        if self.player.hp == 0:
            return f"{self.player.name}は 倒れた！"
        if self.player.hp == player_hp and self.enemy.hp == enemy_hp:
            self.draw = True
            return "お互いにダメージを与えられず、引き分け！"
        return f"{self.player.name}の HP: {self.player.hp}, 相手の{self.enemy.name}の HP: {self.enemy.hp}"

    def run(self):
        while not self.game_over():
            input("Enterキーを押してターンを進めてください")
            result = self.turn()
            print(result)
            print(f"{self.player.name}の HP: {self.player.hp}")
            print(f"{self.enemy.name}の HP: {self.enemy.hp}")

        if self.draw:
            print("引き分け")
        elif self.enemy.hp == 0:
            print("プレイヤーの勝利")
        else:
            print("対戦相手の勝利")


if __name__ == "__main__":
    from pokemon import Pokemon

    player = Pokemon("Pikachu", 100, 20)
    enemy = Pokemon("Charmander", 80, 15)
    battle = Battle(player, enemy)
    battle.run()