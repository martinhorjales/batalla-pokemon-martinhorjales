from dataclasses import dataclass
from typing import Optional


@dataclass
class Move:
    name: str
    url: str
    accuracy: Optional[int]
    power: Optional[int]
    type: str

    def to_dict(self):
        return {
            "name": self.name,
            "url": self.url,
            "accuracy": self.accuracy,
            "power": self.power,
            "type": self.type,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data["name"],
            url=data.get("url", ""),
            accuracy=data.get("accuracy"),
            power=data.get("power"),
            type=data["type"],
        )
