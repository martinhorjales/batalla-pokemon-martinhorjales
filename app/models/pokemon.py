from dataclasses import dataclass

from app.models.move import Move


@dataclass
class Pokemon:
    height: int
    id: int
    name: str
    stats: list
    sprites: dict
    types: list
    weight: int
    moves: list[Move]

    @property
    def height_m(self):
        return self.height / 10

    @property
    def weight_kg(self):
        return self.weight / 10

    @property
    def max_hp(self):
        for stat in self.stats:
            if stat.get("name") == "hp":
                return max(1, int(stat.get("value", 1)) * 3)
        return 1

    def weight_category(self):
        if self.weight < 50:
            return "Light"
        if self.weight < 90:
            return "Normal"
        return "Heavy"

    def to_dict(self):
        return {
            "height": self.height,
            "id": self.id,
            "name": self.name,
            "stats": self.stats,
            "sprites": self.sprites,
            "types": self.types,
            "weight": self.weight,
            "moves": [move.to_dict() for move in self.moves],
            "max_hp": self.max_hp,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            height=data["height"],
            id=data["id"],
            name=data["name"],
            stats=data["stats"],
            sprites=data["sprites"],
            types=data["types"],
            weight=data["weight"],
            moves=[Move.from_dict(move) for move in data["moves"]],
        )
