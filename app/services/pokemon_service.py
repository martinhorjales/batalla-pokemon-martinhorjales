import random

from app.models.battle import Battle, Participant


class PokemonService:

    def __init__(self, repo):
        self.repo = repo

    def list_pokemons(self, pokemon_type="", min_height="", max_weight=""):
        pokemons = self.repo.get_all()

        pokemon_type = (pokemon_type or "").strip().lower()
        if pokemon_type:
            pokemons = [
                pokemon for pokemon in pokemons
                if pokemon_type in [t.lower() for t in pokemon.types]
            ]

        height = self._to_float(min_height)
        if height is not None:
            pokemons = [pokemon for pokemon in pokemons if pokemon.height_m >= height]

        weight = self._to_float(max_weight)
        if weight is not None:
            pokemons = [pokemon for pokemon in pokemons if pokemon.weight_kg <= weight]

        return pokemons

    def find_pokemon(self, text):
        text = (text or "").strip()
        if not text:
            return None
        if text.isdigit():
            return self.repo.get_by_id(int(text))
        return self.repo.get_by_name(text)

    def get_pokemon(self, pokemon_id):
        if pokemon_id is None:
            return None
        return self.repo.get_by_id(pokemon_id)

    def get_featured_pokemon(self):
        pokemons = self.repo.get_all()
        return pokemons[0] if pokemons else None

    def choose_rival(self, pokemon_id, exclude_id=None):
        candidates = [
            pokemon for pokemon in self.repo.get_all()
            if pokemon.id != pokemon_id and pokemon.id != exclude_id
        ]

        if not candidates:
            candidates = [
                pokemon for pokemon in self.repo.get_all()
                if pokemon.id != pokemon_id
            ]

        return random.choice(candidates) if candidates else None

    def create_battle(self, pokemon_id, trainer, exclude_rival_id=None):
        pokemon = self.get_pokemon(pokemon_id)
        if pokemon is None:
            return None

        rival = self.choose_rival(pokemon.id, exclude_rival_id)
        if rival is None:
            return None

        return Battle(
            participants=[
                Participant.create(trainer, pokemon),
                Participant.create("CPU", rival),
            ]
        )

    def _to_float(self, value):
        try:
            return float(value) if value else None
        except (TypeError, ValueError):
            return None
