import os
import random
from time import sleep

from config import WORLD_HEIGHT, WORLD_WIDTH
from sim.agent import Agent
from sim.world import World


def main():
    world = World(WORLD_WIDTH, WORLD_HEIGHT)
    world.populate()
    rng = random.Random()
    agents = []
    while True:
        agent_x = rng.randrange(WORLD_WIDTH)
        agent_y = rng.randrange(WORLD_HEIGHT)
        if world.get_tile(agent_x, agent_y).is_walkable:
            agents.append(Agent(agent_x, agent_y, hunger=52, thirst=52))
            break
    ticks_count = 0
    try:
        while True:
            os.system("clear")
            agent_positions = {agent.pos: "@ " for agent in agents}
            for y, row in enumerate(world.grid):
                line = "".join(
                    agent_positions.get((x, y), str(tile)) for x, tile in enumerate(row)
                )
                print(line)
            # for row in world.grid:
            #     print("".join([str(tile) for tile in row]))
            print("==" * WORLD_WIDTH)
            print(
                f"Hunger: {agents[0].hunger} | "
                f"Thirst: {agents[0].thirst} | "
                f"Energy: {agents[0].energy} | "
                f"Health: {agents[0].health}"
            )
            print(
                f"Tick: {ticks_count} | "
                f"Pos: {agents[0].pos} | "
                f"Target: {agents[0].target_pos} | "
                f"State: {agents[0].state.value} | "
            )
            print("==" * WORLD_WIDTH)
            print(agents[0].path)
            world.tick()
            for agent in agents:
                agent.tick(world, ticks_count)
            ticks_count += 1
            sleep(0.5)
    except KeyboardInterrupt:
        print("\nSimulation Stopped")


if __name__ == "__main__":
    main()
