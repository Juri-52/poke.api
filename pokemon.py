class Pokemon:
    def __init__(self, name, hp, atk):
        self.name = name
        self.hp = hp
        self.atk = atk
    def take_damage(self, damage):
        self.hp = max(self.hp - damage, 0)
    def hit(self, target):
        target.hp = max(target.hp - self.atk, 0)