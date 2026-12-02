from names import PokemonNames


# names.pyのPokemonNamesでnames.csvを読み込む。
# find_allで「ナッシー」を検索し、次の2件が順番に返ることを確認する。
# 1件目のapi_nameはexeggutor、2件目はexeggutor-alola。
def test_exeggutor_has_two_forms() -> None:
    pokedex = PokemonNames("names.csv")

    forms = pokedex.find_all("ナッシー")

    assert len(forms) == 2
    assert forms[0]["api_name"] == "exeggutor"
    assert forms[1]["api_name"] == "exeggutor-alola"


# CLIでの手動確認
# 「ナッシー」を入力し、フォルム番号に9を入れると入力を求め直すこと、
# 次に2を入れるとアローラのすがたを選んで先に進めることを確認する。
