import json
from pathlib import Path

from app.models.movimiento import Movimiento
from app.models.pokemon import Pokemon


class PokemonRepository:

    def _ruta_datos(self):
        return Path(__file__).resolve().parent.parent.parent / "data" / "pokemons-starters.json"

    def _leer_datos(self):
        with self._ruta_datos().open(encoding="utf-8") as f:
            return json.load(f)

    def _crear_pokemon(self, datos):
        movimientos = [Movimiento(**movimiento) for movimiento in datos["moves"]]
        return Pokemon(
            height=datos["height"],
            id=datos["id"],
            name=datos["name"],
            stats=datos["stats"],
            sprites=datos["sprites"],
            types=datos["types"],
            weight=datos["weight"],
            moves=movimientos,
        )

    def obtener_todos(self):
        return [self._crear_pokemon(datos) for datos in self._leer_datos()]

    def obtener_por_id(self, id):
        for datos in self._leer_datos():
            if datos["id"] == id:
                return self._crear_pokemon(datos)
        return None

    def obtener_por_nombre(self, nombre):
        nombre = nombre.lower()
        for datos in self._leer_datos():
            if datos["name"].lower() == nombre:
                return self._crear_pokemon(datos)
        return None
