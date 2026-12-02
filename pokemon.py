from kinou_3.type_match import type_match


class Pokemon:
    def __init__(self, name, hp, atk, type_1=None, type_2=None):
        self.name = name
        self.hp = hp
        self.atk = atk
        self.type_1 = type_1
        self.type_2 = type_2

    def take_damage(self, damage):
        self.hp = max(self.hp - damage, 0)

    def hit(self, target):
        multiplier = 1
        if self.type_1 and target.type_1:
            multiplier = type_match(
                self.type_1,
                None,
                target.type_1,
                target.type_2,
            )[self.type_1]
        target.take_damage(int(self.atk * multiplier))