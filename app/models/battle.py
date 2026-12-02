import random
from dataclasses import dataclass, field
from math import ceil, floor
from typing import Optional

from app.models.move import Move
from app.models.pokemon import Pokemon


class BattleError(Exception):
    """Base exception for battle actions."""


class InvalidMoveError(BattleError):
    """Raised when the user's Pokemon does not know the requested move."""


class BattleFinishedError(BattleError):
    """Raised when a turn is attempted after the battle is over."""


TYPE_CHART = {
    "electric": {"water": 2.0, "flying": 2.0, "grass": 0.5, "electric": 0.5},
    "grass": {"water": 2.0, "fire": 0.5, "grass": 0.5, "poison": 0.5, "flying": 0.5},
    "fire": {"grass": 2.0, "fire": 0.5, "water": 0.5},
    "water": {"fire": 2.0, "water": 0.5, "grass": 0.5},
    "normal": {},
    "flying": {"grass": 2.0, "electric": 0.5},
    "poison": {"grass": 2.0, "poison": 0.5},
}


def type_effectiveness(move_type: str, defender_types: list[str]) -> float:
    chart = TYPE_CHART.get(move_type, {})
    multiplier = 1.0
    for defender_type in defender_types:
        multiplier *= chart.get(defender_type, 1.0)
    return multiplier


@dataclass
class Participant:
    trainer: str
    pokemon: Pokemon
    current_hp: int

    @classmethod
    def create(cls, trainer: str, pokemon: Pokemon):
        return cls(trainer=trainer, pokemon=pokemon, current_hp=pokemon.max_hp)

    @classmethod
    def from_dict(cls, data):
        pokemon = Pokemon.from_dict(data["pokemon"])
        current_hp = int(data.get("current_hp", pokemon.max_hp))
        return cls(
            trainer=data["trainer"],
            pokemon=pokemon,
            current_hp=max(0, min(current_hp, pokemon.max_hp)),
        )

    def to_dict(self):
        return {
            "trainer": self.trainer,
            "pokemon": self.pokemon.to_dict(),
            "current_hp": self.current_hp,
        }


@dataclass
class Turn:
    number: int
    attacker: int
    move: str
    hit: bool
    damage: int
    remaining_hp: int
    critical: bool = False
    effectiveness: float = 1.0
    stab: bool = False

    def to_dict(self):
        return {
            "number": self.number,
            "attacker": self.attacker,
            "move": self.move,
            "hit": self.hit,
            "damage": self.damage,
            "remaining_hp": self.remaining_hp,
            "critical": self.critical,
            "effectiveness": self.effectiveness,
            "stab": self.stab,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            number=data["number"],
            attacker=data["attacker"],
            move=data["move"],
            hit=data["hit"],
            damage=data["damage"],
            remaining_hp=data["remaining_hp"],
            critical=data.get("critical", False),
            effectiveness=data.get("effectiveness", 1.0),
            stab=data.get("stab", False),
        )


@dataclass
class Battle:
    participants: list[Participant]
    turns: list[Turn] = field(default_factory=list)
    winner: Optional[int] = None
    move_options: list[str] = field(default_factory=list)

    def __post_init__(self):
        if len(self.participants) != 2:
            raise ValueError("A battle must have exactly two participants.")

        known_moves = {move.name for move in self.participants[0].pokemon.moves}
        amount = min(4, len(known_moves))
        options = []
        for name in self.move_options:
            if name in known_moves and name not in options:
                options.append(name)

        if len(options) != amount:
            options = self._pick_move_options()

        self.move_options = options

    def _pick_move_options(self):
        names = []
        for move in self.participants[0].pokemon.moves:
            if move.name not in names:
                names.append(move.name)

        amount = min(4, len(names))
        return random.sample(names, amount)

    @property
    def available_moves(self):
        moves_by_name = {move.name: move for move in self.participants[0].pokemon.moves}
        return [moves_by_name[name] for name in self.move_options if name in moves_by_name]

    def attack(self, move_name: str) -> None:
        if self.is_over():
            raise BattleFinishedError("The battle is already over.")

        attacker = self.participants[0]
        move = next((move for move in attacker.pokemon.moves if move.name == move_name), None)
        if move is None:
            raise InvalidMoveError(f"{attacker.pokemon.name} does not know {move_name}.")

        self._execute_turn(0, move)

        if not self.is_over():
            rival_move = self._choose_rival_move()
            if rival_move is not None:
                self._execute_turn(1, rival_move)

    def current_hp(self, participant: int) -> int:
        if participant not in (0, 1):
            raise ValueError("Participant must be 0 or 1.")
        return self.participants[participant].current_hp

    def hp_percentage(self, participant: int) -> float:
        if participant not in (0, 1):
            raise ValueError("Participant must be 0 or 1.")
        current = self.participants[participant]
        if current.pokemon.max_hp <= 0:
            return 0.0
        return round(current.current_hp / current.pokemon.max_hp * 100, 1)

    def is_over(self) -> bool:
        return self.winner is not None

    def log(self) -> list[str]:
        entries = []

        for turn in self.turns:
            attacker = self.participants[turn.attacker]
            defender = self.participants[1 - turn.attacker]

            if turn.hit:
                text = (
                    f"Turn {turn.number}: {attacker.trainer}'s {attacker.pokemon.name} "
                    f"used {turn.move} and hit for {turn.damage} damage."
                )
                if turn.critical:
                    text += " A critical hit!"
                if turn.effectiveness > 1:
                    text += " It's super effective!"
                elif turn.effectiveness < 1:
                    text += " It's not very effective..."
                if turn.stab:
                    text += " Same-type attack bonus."
            else:
                text = (
                    f"Turn {turn.number}: {attacker.trainer}'s {attacker.pokemon.name} "
                    f"used {turn.move}, but it missed."
                )

            text += (
                f" {defender.trainer}'s {defender.pokemon.name} has "
                f"{turn.remaining_hp}/{defender.pokemon.max_hp} HP left."
            )
            entries.append(text)

        return entries

    def _execute_turn(self, attacker_index: int, move: Move) -> None:
        attacker = self.participants[attacker_index]
        defender = self.participants[1 - attacker_index]

        hit = self._roll_hit(move)
        critical = False
        effectiveness = type_effectiveness(move.type, defender.pokemon.types)
        stab = move.type in attacker.pokemon.types
        damage = 0

        if hit:
            critical = random.random() < 0.10
            damage = self._calculate_damage(
                move, defender, effectiveness, stab, critical
            )
            defender.current_hp = max(0, defender.current_hp - damage)

        self.turns.append(
            Turn(
                number=len(self.turns) + 1,
                attacker=attacker_index,
                move=move.name,
                hit=hit,
                damage=damage,
                remaining_hp=defender.current_hp,
                critical=critical,
                effectiveness=effectiveness,
                stab=stab,
            )
        )

        if defender.current_hp == 0:
            self.winner = attacker_index

    def _roll_hit(self, move: Move) -> bool:
        if move.accuracy is None:
            return True
        return random.uniform(0, 100) < move.accuracy

    def _calculate_damage(
        self,
        move: Move,
        defender: Participant,
        effectiveness: float,
        stab: bool,
        critical: bool,
    ) -> int:
        max_hp = defender.pokemon.max_hp
        min_damage = max(1, ceil(max_hp * 0.15))
        max_damage = max(min_damage, floor(max_hp * 0.30))

        power = move.power if move.power is not None else 40
        power = max(20, min(150, power))
        percent = 15 + 15 * (power / 150) + random.uniform(-2, 2)

        if effectiveness > 1:
            percent += 4
        elif effectiveness < 1:
            percent -= 4

        if stab:
            percent += 2

        if critical:
            percent = 30

        percent = max(15, min(30, percent))
        damage = round(max_hp * percent / 100)
        return max(min_damage, min(max_damage, damage))

    def _choose_rival_move(self) -> Optional[Move]:
        rival = self.participants[1]
        moves = rival.pokemon.moves

        if not moves:
            return None

        if random.random() < 0.7:
            player = self.participants[0]

            def score(move):
                power = move.power if move.power is not None else 40
                return power * type_effectiveness(move.type, player.pokemon.types)

            return max(moves, key=score)

        return random.choice(moves)

    def to_dict(self):
        return {
            "participants": [participant.to_dict() for participant in self.participants],
            "turns": [turn.to_dict() for turn in self.turns],
            "winner": self.winner,
            "move_options": list(self.move_options),
        }

    @classmethod
    def from_dict(cls, data):
        participants_data = data["participants"]
        if len(participants_data) != 2:
            raise ValueError("A battle must have exactly two participants.")

        participants = [Participant.from_dict(participant) for participant in participants_data]
        turns = [Turn.from_dict(turn) for turn in data.get("turns", [])]
        winner = data.get("winner")
        if winner is not None and winner not in (0, 1):
            raise ValueError("Winner must be 0, 1 or None.")

        battle = cls(
            participants=participants,
            turns=turns,
            winner=winner,
            move_options=list(data.get("move_options", [])),
        )

        if battle.winner is None:
            for index, participant in enumerate(battle.participants):
                if participant.current_hp <= 0:
                    battle.winner = 1 - index
                    break

        return battle
