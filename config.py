GAME_TITLE: str = "Living World Sim"
WORLD_WIDTH: int = 20
WORLD_HEIGHT: int = 20
FPS: int = 60
BASE_TICK_PER_SECOND: int = 2
TILE_SIZE = 32
HUD_WIDTH = 260
NUM_AGENTS = 3
HYSTERESIS_BONUS: float = 0.2  # propency to persue the same activity as before

BG_HUD = (28, 30, 36)
TEXT_PRIMARY = (242, 242, 242)
TEXT_MUTED = (182, 182, 182)
AGENT_COLOR = (245, 210, 74)
DEAD_COLOR = (110, 110, 110)
HIGHLIGHT_COLOR = (255, 255, 255)

RESOURCES: dict[str, dict[str, int]] = {
    "berry": {
        "count": 7,  # starting number of berry bushes on the map
        "amount": 50,  # number of berries per berry bush
        "max_amount": 100,  # max number of berries per berry bush
        "increase_amount": 20,
        "regen_interval": 25,  # number of tick before number of berries in bush increases by increase_amount
    },
    "tree": {
        "count": 14,
        "amount": 70,
        "max_amount": 140,
        "increase_amount": 20,
        "regen_interval": 50,
    },
    "water": {
        "count": 3,
        "amount": 1000,
        "max_amount": 2000,
        "increase_amount": 100,
        "regen_interval": 25,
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
