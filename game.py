class Battle:
    def __init__(self, player, enemy):
        self.player = player
        self.enemy = enemy
    def game_over(self):
        return self.player.hp == 0 or self.enemy.hp == 0
    def turn(self):
        if self.game_over():
            return "対戦終了"
        self.player.hit(self.enemy)
        if self.enemy.hp == 0:
            return f"相手の {self.enemy.name}は 倒れた！"
        self.enemy.hit(self.player)
        if self.player.hp == 0:
            return f"{self.player.name}は 倒れた！"
        return f"{self.player.name}の HP: {self.player.hp}, 相手の{self.enemy.name}の HP: {self.enemy.hp}"

    def run(self):
        while not self.game_over():
            input("Enterキーを押してターンを進めてください")
            result = self.turn()
            print(result)
            print(f"{self.player.name}の HP: {self.player.hp}")
            print(f"{self.enemy.name}の HP: {self.enemy.hp}")

        if self.enemy.hp == 0:
            print("プレイヤーの勝利")
        else:
            print("対戦相手の勝利")


if __name__ == "__main__":
    from pokemon import Pokemon

    player = Pokemon("Pikachu", 100, 20)
    enemy = Pokemon("Charmander", 80, 15)
    battle = Battle(player, enemy)
    battle.run()