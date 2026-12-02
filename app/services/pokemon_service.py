import random


class PokemonService:

    def __init__(self, repo):
        self.repo = repo

    def listar_pokemons(self, tipo="", altura_min="", peso_max=""):
        pokemons = self.repo.obtener_todos()

        tipo = (tipo or "").strip().lower()
        if tipo:
            pokemons = [p for p in pokemons if tipo in [t.lower() for t in p.types]]

        altura = self._convertir_float(altura_min)
        if altura is not None:
            pokemons = [p for p in pokemons if p.altura_m >= altura]

        peso = self._convertir_float(peso_max)
        if peso is not None:
            pokemons = [p for p in pokemons if p.peso_kg <= peso]

        return pokemons

    def buscar_por_nombre_o_id(self, texto):
        texto = (texto or "").strip()
        if not texto:
            return None
        if texto.isdigit():
            return self.repo.obtener_por_id(int(texto))
        return self.repo.obtener_por_nombre(texto)

    def obtener_pokemon(self, pokemon_id):
        if pokemon_id is None:
            return None
        return self.repo.obtener_por_id(pokemon_id)

    def obtener_pokemon_destacado(self):
        pokemons = self.repo.obtener_todos()
        return pokemons[0] if pokemons else None

    def obtener_rival(self, pokemon_id):
        candidatos = [p for p in self.repo.obtener_todos() if p.id != pokemon_id]
        return random.choice(candidatos) if candidatos else None

    def seleccionar_ataques(self, pokemon, cantidad=4):
        total = len(pokemon.moves)
        if total <= cantidad:
            return list(range(total))
        return random.sample(range(total), cantidad)

    def preparar_batalla(self, pokemon_id, rival_id=None, ataques=None):
        pokemon = self.obtener_pokemon(pokemon_id)
        if pokemon is None:
            return None

        rival = self.obtener_pokemon(rival_id) if rival_id is not None else None
        if rival is None or rival.id == pokemon.id:
            rival = self.obtener_rival(pokemon.id)

        if rival is None:
            return None

        cantidad = min(4, len(pokemon.moves))
        indices = ataques if isinstance(ataques, list) else []
        if len(indices) != cantidad or any(
            not isinstance(indice, int) or indice < 0 or indice >= len(pokemon.moves)
            for indice in indices
        ):
            indices = self.seleccionar_ataques(pokemon, cantidad)

        return pokemon, rival, indices

    def _convertir_float(self, valor):
        try:
            return float(valor) if valor else None
        except (TypeError, ValueError):
            return None
