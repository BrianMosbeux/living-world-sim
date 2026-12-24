GAME_TITLE: str = "Living World Sim"
WORLD_WIDTH: int = 20
WORLD_HEIGHT: int = 20
FPS: int = 60
BASE_TICK_PER_SECOND: int = 2
TILE_SIZE = 32
HUD_WIDTH = 260
NUM_AGENTS = 3
HYSTERESIS_BONUS: float = 0.2  # propency to persue the same activity as before
CARRY_CAPACITY: int = 10  # the total amount of resources an agent can carry
TARGET_BERRIES: int = 15 * NUM_AGENTS  # amount of berries desired in stockpile
TARGET_WOOD: int = 15 * NUM_AGENTS  # amount of wood desired in stockpile
HARVEST_RATE: int = 3  # number of resource harvested by agent per tick
HUNGER_PER_BERRY: int = 10  # units of hunger replenished when eating a berry
THIRST_PER_WATER: int = 10


BG_HUD = (28, 30, 36)
TEXT_PRIMARY = (242, 242, 242)
TEXT_MUTED = (182, 182, 182)
AGENT_COLOR = (245, 210, 74)
DEAD_COLOR = (110, 110, 110)
HIGHLIGHT_COLOR = (255, 255, 255)

RESOURCES: dict[str, dict[str, int]] = {
    "berry": {
        "count": 7,  # starting number of berry bushes on the map
        "amount": 15,  # number of berries per berry bush
        "max_amount": 15,  # max number of berries per berry bush
        "increase_amount": 1,
        "regen_interval": 30,  # number of tick before number of berries in bush increases by increase_amount
    },
    "tree": {
        "count": 14,
        "amount": 20,
        "max_amount": 20,
        "increase_amount": 1,
        "regen_interval": 30,
    },
    "water": {
        "count": 3,
        "amount": 200,
        "max_amount": 200,
        "increase_amount": 10,
        "regen_interval": 30,
    },
}

TERRAIN_MOVE_TICKS: dict[str, int] = {
    "grass": 1,
    "steppe": 1,
    "forest": 2,
    "desert": 2,
    "mountain": 4,
    "water": 6,
}

RESOURCE_MOVE_PENALTY: dict[str, int] = {
    "berry": 1,
    "tree": 1,
}
