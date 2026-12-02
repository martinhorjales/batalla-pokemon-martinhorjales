from dataclasses import dataclass

from app.models.movimiento import Movimiento


@dataclass
class Pokemon:
    height: int
    id: int
    name: str
    stats: list
    sprites: dict
    types: list
    weight: int
    moves: list[Movimiento]

    @property
    def altura_m(self):
        return self.height / 10

    @property
    def peso_kg(self):
        return self.weight / 10

    def categoria_peso(self):
        if self.weight < 50:
            return "Light"
        if self.weight < 90:
            return "Normal"
        return "Heavy"
