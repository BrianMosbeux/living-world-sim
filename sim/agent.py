from enum import Enum

from config import HYSTERESIS_BONUS
from sim.pathfinding import greedy, is_adjacent
from sim.world import ResourceKind, World


class Activity(Enum):
    IDLE = "explore"
    SEEK_WATER = "seek_water"
    SEEK_FOOD = "seek_food"
    SEEK_WOOD = "chop_wood"
    SEEK_REST = "seek_rest"
    STOCKPILE = "stockpile"
    EXPLORE = "explore"


class Agent:
    def __init__(
        self,
        x: int,
        y: int,
        is_alive: bool = True,
        hunger: int = 100,
        thirst: int = 100,
        energy: int = 100,
        health: int = 100,
        activity: Activity = Activity.EXPLORE,
    ) -> None:
        self.x = x
        self.y = y
        self.is_alive = is_alive
        self.hunger = hunger
        self.thirst = thirst
        self.energy = energy
        self.health = health
        self.inventory: dict[ResourceKind, int] = {}
        self.activity = activity
        self.target_pos: tuple[int, int] | None = None
        self.path: list[tuple[int, int]] = []
        self.move_cooldown: int = 0

    @property
    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)

    def update_need(self, ticks_count: int) -> None:
        if ticks_count % 2 == 0:
            self.hunger = max(0, self.hunger - 1)
            self.thirst = max(0, self.thirst - 1)
            self.energy = max(0, self.energy - 1)
        if self.thirst <= 0 or self.hunger <= 0 or self.energy <= 0:
            self.health = max(0, self.health - 1)

    def clear_target(self, world: World) -> None:
        world.release_resource(self.target_pos)
        self.target_pos = None
        self.path.clear()

    def set_target(
        self, world: World, pos: tuple[int, int] | None, claim: bool = False
    ) -> None:
        self.clear_target(world)
        self.target_pos = pos
        if pos is not None and claim:
            world.claim_resource(pos)

    def activity_score(self) -> dict[Activity, float]:
        scores: dict[Activity, float] = {
            Activity.SEEK_WATER: (100 - self.thirst) / 100,
            Activity.SEEK_FOOD: (100 - self.hunger) / 100,
            Activity.SEEK_REST: (100 - self.energy) / 100,
            Activity.EXPLORE: 0.15,
        }

        if self.activity in scores:
            scores[self.activity] += HYSTERESIS_BONUS
        return scores

    def update_activity(self, world: World) -> None:
        if self.health <= 0:
            self.is_alive = False
            self.clear_target(world)
            return
        previous = self.activity
        scores = self.activity_score()

        self.activity = max(scores, key=scores.get)

        if self.activity != previous:
            self.clear_target(world)

    def is_target_valid(self, world: World) -> bool:
        if self.target_pos is None:
            return False
        tile = world.get_tile(*self.target_pos)
        match self.activity:
            case Activity.SEEK_FOOD:
                return (
                    tile.resource is not None
                    and tile.resource.kind == ResourceKind.BERRY
                    and not tile.resource.is_depleted
                )
            case Activity.SEEK_WOOD:
                return (
                    tile.resource is not None
                    and tile.resource.kind == ResourceKind.TREE
                    and not tile.resource.is_depleted
                )
            case Activity.SEEK_WATER:
                return (
                    tile.resource is not None
                    and tile.resource.kind == ResourceKind.WATER
                    and not tile.resource.is_depleted
                )
            case Activity.EXPLORE:
                return self.pos != self.target_pos
            case _:
                return True

    def ensure_target(self, world: World) -> None:
        if self.is_target_valid(world):
            return

        match self.activity:
            case Activity.SEEK_FOOD:
                target_res = world.find_closest_resource(ResourceKind.BERRY, self.pos)
                new_pos = target_res.pos if target_res else None
            case Activity.SEEK_WOOD:
                target_res = world.find_closest_resource(ResourceKind.TREE, self.pos)
                new_pos = target_res.pos if target_res else None
            case Activity.SEEK_WATER:
                target_res = world.find_closest_resource(ResourceKind.WATER, self.pos)
                new_pos = target_res.pos if target_res else None
            case Activity.SEEK_REST:
                new_pos = self.pos  # rest in place for now
            case Activity.EXPLORE:
                tx = world.rng.randrange(world.width)
                ty = world.rng.randrange(world.height)
                new_pos = (tx, ty)

        target_is_harvestable: bool = self.activity in (
            Activity.SEEK_WATER,
            Activity.SEEK_WOOD,
            Activity.SEEK_FOOD,
        )
        self.set_target(world, new_pos, target_is_harvestable)

        need_path = (
            self.target_pos is not None
            and self.target_pos != self.pos
            and not (target_is_harvestable and is_adjacent(self.target_pos, self.pos))
        )
        if need_path:
            self.path = greedy(world, self.pos, self.target_pos)
        else:
            self.path = []

    def continue_path(self, world: World) -> bool:
        if self.move_cooldown > 0:
            self.move_cooldown -= 1
            return True
        if not self.path:
            return False
        self.x, self.y = self.path.pop(0)
        tile = world.get_tile(*self.pos)
        self.move_cooldown = max(0, tile.move_cost - 1)
        return True

    def perform_action(self, world: World) -> None:
        if self.target_pos is None or not is_adjacent(self.pos, self.target_pos):
            return
        tile = world.get_tile(*self.target_pos)
        match self.activity:
            case Activity.SEEK_FOOD:
                if (
                    tile.resource is not None
                    and tile.resource.kind == ResourceKind.BERRY
                ):
                    harvested = tile.resource.harvest(20)
                    needed = 100 - self.hunger
                    if harvested > needed:
                        self.hunger = 100
                        if self.inventory.get(tile.resource.kind, None):
                            self.inventory[tile.resource.kind] += harvested - needed
                        else:
                            self.inventory[tile.resource.kind] = harvested - needed

                    self.hunger = min(self.hunger + tile.resource.harvest(20), 100)
            case Activity.SEEK_WATER:
                if (
                    tile.resource is not None
                    and tile.resource.kind == ResourceKind.WATER
                ):
                    self.thirst = min(self.thirst + tile.resource.harvest(20), 100)
            case Activity.EXPLORE:
                if tile.is_walkable:
                    self.x, self.y = self.target_pos

            case Activity.SEEK_REST:
                self.energy = min(100, self.energy + 5)
                self.hunger = max(0, self.hunger - 1)
                self.thirst = max(0, self.thirst - 1)

            case _:
                return
        if tile.resource and tile.resource.is_depleted:
            self.clear_target(world)

    def tick(self, world: World, ticks_count: int) -> None:
        if not self.is_alive:
            return
        self.update_need(ticks_count)
        self.update_activity(world)
        if not self.is_alive:
            return
        self.ensure_target(world)

        if self.continue_path(world):
            return
        self.perform_action(world)
