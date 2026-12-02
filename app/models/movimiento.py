from dataclasses import dataclass
from typing import Optional


@dataclass
class Movimiento:
    name: str
    url: str
    accuracy: Optional[int]
    power: Optional[int]
    type: str
