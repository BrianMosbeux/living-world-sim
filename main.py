import os
from time import sleep

from sim.world import World


def main():
    world = World(20, 20)
    world.populate()
    try:
        while True:
            os.system("clear")
            for row in world.grid:
                print("".join([str(tile) for tile in row]))
            print("==" * 20)
            print(world.resources)
            print("==" * 20)
            for resource in world.resources:
                resource.harvest()
            world.tick()
            sleep(1)
    except KeyboardInterrupt:
        print("\nSimulation Stopped")


if __name__ == "__main__":
    main()
