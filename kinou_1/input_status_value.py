from kinou_1.calculate_status import calculate_hp, calculate_status

def input_status_value(hp, atk):
    while True:
        try:
            level = int(input("ポケモンのレベルを入力（1-100）："))
            if level < 1 or level > 100:
                print("エラー：レベルは1から100の範囲で入力してください")
                continue
            hp_iv = int(input("HP個体値を入力（0-31）："))
            if hp_iv < 0 or hp_iv > 31:
                print("エラー：HP個体値は0から31の範囲で入力してください")
                continue
            hp_ev = int(input("HP努力値を入力（0-252）："))
            if hp_ev < 0 or hp_ev > 252:
                print("エラー：HP努力値は0から252の範囲で入力してください")
                continue
            atk_iv = int(input("こうげき個体値を入力（0-31）："))
            if atk_iv < 0 or atk_iv > 31:
                print("エラー：こうげき個体値は0から31の範囲で入力してください")
                continue
            atk_ev = int(input("こうげき努力値を入力（0-252）："))
            if atk_ev < 0 or atk_ev > 252:
                print("エラー：こうげき努力値は0から252の範囲で入力してください")
                continue
            nature = int(input("性格による補正を入力（-1：0.9倍 / 0：1.0倍 / 1：1.1倍）："))
            if nature not in [-1, 0, 1]:
                print("エラー：性格補正は-1、0、1のいずれかで入力してください")
                continue
            calculated_hp = calculate_hp(hp, level, hp_iv, hp_ev)
            calculated_atk = calculate_status(atk, level, atk_iv, atk_ev, nature)
            return calculated_hp, calculated_atk
        except ValueError:
            print("エラー：数値を入力してください")