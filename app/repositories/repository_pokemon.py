import json
from pathlib import Path

from app.models.move import Move
from app.models.pokemon import Pokemon


class PokemonRepository:

    def _data_path(self):
        return Path(__file__).resolve().parent.parent.parent / "data" / "pokemons-starters.json"

    def _load_data(self):
        with self._data_path().open(encoding="utf-8") as f:
            return json.load(f)

    def _build_pokemon(self, data):
        moves = [Move(**move) for move in data["moves"]]
        return Pokemon(
            height=data["height"],
            id=data["id"],
            name=data["name"],
            stats=data["stats"],
            sprites=data["sprites"],
            types=data["types"],
            weight=data["weight"],
            moves=moves,
        )

    def get_all(self):
        return [self._build_pokemon(data) for data in self._load_data()]

    def get_by_id(self, pokemon_id):
        for data in self._load_data():
            if data["id"] == pokemon_id:
                return self._build_pokemon(data)
        return None

    def get_by_name(self, name):
        name = name.lower()
        for data in self._load_data():
            if data["name"].lower() == name:
                return self._build_pokemon(data)
        return None
