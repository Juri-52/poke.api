import csv

class PokemonNames:
    def __init__(self, csv_file):
        self.names = {}
        self.forms = {}
        with open(csv_file, "r", encoding="UTF-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                api_name = row["api_name"]
                self.names[api_name] = row["japanese_name"]
                self.forms[api_name] = row.get("form") or ""

    def find_all(self, japanese_name):
        return [
            {"api_name": api_name, "form": self.forms[api_name]}
            for api_name, name in self.names.items()
            if name == japanese_name
        ]

    def find(self, japanese_name):
        matches = self.find_all(japanese_name)
        return matches[0]["api_name"] if matches else None