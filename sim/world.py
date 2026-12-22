import random
from dataclasses import dataclass
from enum import Enum

from config import RESOURCE_MOVE_PENALTY, RESOURCES, TERRAIN_MOVE_TICKS


class Terrain(Enum):
    GRASS = "grass"
    STEPPE = "steppe"
    FOREST = "forest"
    DESERT = "desert"
    MOUNTAIN = "mountain"
    WATER = "water"


class ResourceKind(Enum):
    BERRY = "berry"
    TREE = "tree"
    STONE = "stone"
    FISH = "fish"
    WATER = "water"


@dataclass
class Resource:
    kind: ResourceKind
    x: int
    y: int
    amount: int
    max_amount: int
    regen_interval: int  # ticks needed to regen 1 resource amount
    ticks_since_regen: int = 0

    @property
    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)

    @property
    def is_depleted(self) -> bool:
        return self.amount <= 0

    def tick(self) -> None:
        if self.amount >= self.max_amount:
            self.ticks_since_regen = 0
            return
        self.ticks_since_regen += 1
        if self.ticks_since_regen >= self.regen_interval:
            self.amount += max(
                self.amount + RESOURCES[self.kind.value]["increase_amount"],
                RESOURCES[self.kind.value]["max_amount"],
            )
            self.ticks_since_regen = 0

    def harvest(self, quantity: int = 1) -> int:
        taken = min(self.amount, quantity)
        self.amount -= taken
        return taken

    def __repr__(self) -> str:
        return f"Resource({self.kind.value}, {self.amount}, {self.ticks_since_regen})"


@dataclass
class Tile:
    x: int
    y: int
    z: int = 0  # elevation
    terrain: Terrain = Terrain.GRASS
    resource: Resource | None = None

    @property
    def is_walkable(self) -> bool:
        return self.terrain != Terrain.WATER

    @property
    def move_cost(self) -> int:
        cost = TERRAIN_MOVE_TICKS.get(self.terrain.value, 1)
        if self.resource and not self.resource.is_depleted:
            cost += RESOURCE_MOVE_PENALTY.get(self.resource.kind.value, 0)
        return cost

    def __repr__(self) -> str:
        if self.resource and not self.resource.is_depleted:
            match self.resource.kind:
                case ResourceKind.BERRY:
                    return "b "
                case ResourceKind.TREE:
                    return "t "
                case ResourceKind.WATER:
                    return "~ "
                case _:
                    raise ValueError(
                        f"No representation available for resource type {self.resource.kind}"
                    )

        match self.terrain:
            case Terrain.WATER:
                return "~ "
            case Terrain.GRASS:
                return ". "
            case _:
                raise ValueError(
                    f"No representation available for terrain type {self.terrain}"
                )


class World:
    def __init__(self, width: int, height: int, seed: int | None = None) -> None:
        self.width = width
        self.height = height
        self.grid: list[list[Tile]] = [
            [Tile(x, y) for x in range(width)] for y in range(height)
        ]
        self.resources: list[Resource] = []
        self.claimed_resources: set[tuple[int, int]] = set()
        self.rng = random.Random(seed)

    def in_bounds(self, x, y) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def get_tile(self, x, y) -> Tile:
        if not self.in_bounds(x, y):
            raise IndexError(f"Tile({x}, {y}) is not within the world borders")
        return self.grid[y][x]

    def is_walkable(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.get_tile(x, y).is_walkable

    def add_resource(self, resource: Resource) -> None:
        tile = self.get_tile(resource.x, resource.y)
        if tile.resource is not None:
            raise ValueError(
                f"tile in {resource.pos} already contains {tile.resource.kind}"
            )
        tile.resource = resource
        self.resources.append(resource)

    def populate(
        self,
        water_patches: int = RESOURCES["water"]["count"],
        berry_count: int = RESOURCES["berry"]["count"],
        tree_count: int = RESOURCES["tree"]["count"],
    ) -> None:
        # add water patches
        for _ in range(water_patches):
            cx = self.rng.randrange(self.width)
            cy = self.rng.randrange(self.height)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if self.in_bounds(cx + dx, cy + dy):
                        tile = self.get_tile(cx + dx, cy + dy)
                        if tile.terrain == Terrain.WATER:
                            continue
                        tile.terrain = Terrain.WATER
                        resource = Resource(
                            kind=ResourceKind.WATER,
                            x=tile.x,
                            y=tile.y,
                            amount=RESOURCES["water"]["amount"],
                            max_amount=RESOURCES["water"]["max_amount"],
                            regen_interval=RESOURCES["water"]["regen_interval"],
                        )
                        self.add_resource(resource)

        self.spawn_resources(
            kind=ResourceKind.BERRY,
            count=berry_count,
            amount=RESOURCES["berry"]["amount"],
            max_amount=RESOURCES["berry"]["max_amount"],
            regen_interval=RESOURCES["berry"]["regen_interval"],
        )
        self.spawn_resources(
            kind=ResourceKind.TREE,
            count=tree_count,
            amount=RESOURCES["tree"]["amount"],
            max_amount=RESOURCES["tree"]["max_amount"],
            regen_interval=RESOURCES["tree"]["regen_interval"],
        )

    def spawn_resources(
        self,
        kind: ResourceKind,
        count: int,
        amount: int,
        max_amount: int,
        regen_interval: int,
    ) -> None:
        resource_placed = 0
        placement_attempt = 0
        max_attempt = count * 10

        while resource_placed < count and placement_attempt < max_attempt:
            placement_attempt += 1
            x = self.rng.randrange(self.width)
            y = self.rng.randrange(self.height)
            tile = self.get_tile(x, y)
            resource = Resource(
                kind,
                x,
                y,
                amount=amount,
                max_amount=max_amount,
                regen_interval=regen_interval,
            )
            if tile.terrain == Terrain.GRASS and tile.resource is None:
                self.add_resource(resource)
                resource_placed += 1

    def claim_resource(self, pos: tuple[int, int]) -> None:
        self.claimed_resources.add(pos)

    def release_resource(self, pos: tuple[int, int] | None) -> None:
        if pos is not None:
            self.claimed_resources.discard(pos)

    def find_closest_resource(
        self, kind: ResourceKind, origin: tuple[int, int]
    ) -> Resource | None:
        ox, oy = origin
        candidates: list[Resource] = []
        for res in self.resources:
            if (
                res.kind == kind
                and not res.is_depleted
                and res.pos not in self.claimed_resources
            ):
                candidates.append(res)
        if not candidates:
            return None
        return min(candidates, key=lambda t: abs(t.x - ox) + abs(t.y - oy))

    def get_walkable_neighbors(self, center: tuple[int, int]) -> list[tuple[int, int]]:
        cx, cy = center
        neighbors: list[tuple[int, int]] = []
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            nx, ny = cx + dx, cy + dy
            if self.is_walkable(nx, ny):
                neighbors.append((nx, ny))
        return neighbors

    def get_cost(self, from_pos: tuple[int, int], to_pos: tuple[int, int]) -> int:
        return self.get_tile(*to_pos).move_cost

    def tick(self) -> None:
        for resource in self.resources:
            resource.tick()
