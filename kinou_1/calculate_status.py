def calculate_hp(base_hp, level=50, iv=0, ev=0):
    hp = ((base_hp * 2 + iv + (ev // 4)) * level) // 100 + level + 10
    return int(hp)

def calculate_status(base_status, level=50, iv=0, ev=0, nature=0):
    if nature == 1:
        nature = 1.1
    elif nature == 0:
        nature = 1.0
    elif nature == -1:
        nature = 0.9
    status = (((base_status * 2 + iv + (ev // 4)) * level) // 100 + 5) * nature
    return int(status)