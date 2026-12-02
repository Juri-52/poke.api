from kinou_1.calculate_status import calculate_hp, calculate_status


# calculate_hpで、HPの種族値95、レベル50、個体値31、努力値252からHPが202になることを確認する。
# calculate_hpはkinou_1/calculate_status.pyにある。
def test_calculate_hp() -> None:
    hp = calculate_hp(base_hp=95, level=50, iv=31, ev=252)

    assert hp == 202


# calculate_statusで、こうげきの種族値105、レベル50、個体値31、努力値252、
# 性格補正1（1.1倍）から、こうげきが172になることを確認する。
def test_calculate_attack() -> None:
    attack = calculate_status(
        base_status=105, level=50, iv=31, ev=252, nature=1
    )

    assert attack == 172


# CLIでの手動確認
# 1. cli.pyを起動し、「ナッシー」のアローラのすがた（2）を選ぶ。
# 2. レベル50、HPとこうげきの個体値31・努力値252、性格補正1を入力する。
# 3. 相手は「ヒトカゲ」にし、レベル50、個体値・努力値・性格補正はすべて0にする。
# 4. 対戦前のHP・こうげきと、対戦後のこうげきを見比べる。
#    最初にHP202・こうげき172と表示されたら、対戦後もこうげきは172のはず。
#    現在のコードでどの値が表示されるか調べ、値が変わる理由を説明する。
