import csv

class PokemonNames:
    def __init__(self, csv_file):
        self.names = {}
        with open(csv_file, "r", encoding="UTF-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.names[row["api_name"]] = row["japanese_name"]
    def find(self, japanese_name):
        if japanese_name in self.names.values():
            for api_name, jp_name in self.names.items():
                if jp_name == japanese_name:
                    return api_name
        return None