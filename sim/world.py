from dataclasses import dataclass
from enum import Enum


class Terrain(Enum):
    GRASS = "grass"
    STEPPE = "steppe"
    FOREST = "forest"
    DESERT = "desert"
    MONTAIN = "montain"
    WATER = "water"


@dataclass
class Resource:
    kind: str
    x = int
    y = int
    amount = int
    max_amount = int
    regen_rate = int


@dataclass
class Tile:
    x: int
    y: int
    terrain: Terrain = Terrain.GRASS
    resource: Resource | None = None

    @property
    def is_walkable(self):
        return self.terrain != Terrain.WATER
