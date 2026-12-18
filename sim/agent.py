from enum import Enum

from sim.pathfinding import greedy
from sim.world import ResourceKind, World


class State(Enum):
    SEEK_FOOD = "seek_food"
    SEEK_WATER = "seek_water"
    CHOP_WOOD = "chop_wood"
    REST = "rest"
    EXPLORE = "explore"


class Agent:
    def __init__(
        self,
        x: int,
        y: int,
        hunger: int = 0,
        thirst: int = 0,
        energy: int = 0,
        state: State = State.EXPLORE,
    ) -> None:
        self.x = x
        self.y = y
        self.hunger = hunger
        self.thirst = thirst
        self.energy = energy
        self.inventory: dict[ResourceKind, int] = {}
        self.state = state
        self.target_pos: tuple[int, int] | None = None
        self.path: list[tuple[int, int]] | None = None

    @property
    def pos(self) -> tuple[int, int]:
        return (self.x, self.y)

    def update_state(self) -> None:
        if self.hunger >= 6:
            self.state = State.SEEK_FOOD
        elif self.hunger <= 0:
            self.state = State.EXPLORE

    def tick(self, world: World, ticks_count: int) -> None:
        if ticks_count % 2 == 0:
            self.hunger += 1
        self.update_state()
        match self.state:
            case State.SEEK_FOOD:
                """
                    if there is a target and the target is a berry bush, keep target and continue path
                    else find new target and get a new path

                """
                target = None
                if (
                    self.target_pos
                    and world.get_tile(*self.target_pos).resource
                    and world.get_tile(*self.target_pos).resource.kind
                    == ResourceKind.BERRY
                    and not world.get_tile(*self.target_pos).resource.is_depleted
                ):
                    target = world.get_tile(*self.target_pos).resource

                else:
                    target = world.find_closest_resource(
                        kind=ResourceKind.BERRY, origin=self.pos
                    )
                if target is None:
                    self.state = State.EXPLORE
                    return
                self.target_pos = target.pos
                self.path = greedy(world, self.pos, self.target_pos)
                if self.path:
                    self.x, self.y = self.path[0]
                    self.path.pop(0)
                    return
                self.hunger -= max(target.harvest(3), 0)
