WORLD_WIDTH = 20
WORLD_HEIGHT = 20

REGEN_INTERVAL = {
    "berry": 25,
    "tree": 50,
    "fish": 25,
}

RESOURCES = {
    "berry": {
        "count": 7,  # starting number of berry bushes on the map
        "amount": 5,  # number of berries per berry bush
        "max_amount": 10,  # max number of berries per berry bush
        "regen_interval": 25,  # number of tick before number of berries in bush increases by 1
    },
    "tree": {"count": 14, "amount": 7, "max_amount": 14, "regen_interval": 50},
}
