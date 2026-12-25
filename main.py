import random

import pygame

from config import BASE_TICK_PER_SECOND, FPS, NUM_AGENTS, WORLD_HEIGHT, WORLD_WIDTH
from render import renderer
from render.renderer import Renderer
from sim.agent import Agent
from sim.world import Stockpile, World


def spawn_agents(world: World, rng: random.Random):
    while True:
        agent_x = rng.randrange(world.width)
        agent_y = rng.randrange(world.height)
        if world.get_tile(agent_x, agent_y).is_walkable:
            return Agent(agent_x, agent_y, hunger=52, thirst=52)


def main():
    pygame.init()
    clock = pygame.time.Clock()
    running = True

    world = World(WORLD_WIDTH, WORLD_HEIGHT)
    world.populate()

    renderer = Renderer(world)

    rng = random.Random()

    agents = [spawn_agents(world, rng) for _ in range(NUM_AGENTS)]
    ticks_count = 0

    dt: float = 0.0
    accumulator: float = 0.0
    speed: int = 1
    paused: bool = False
    selected_agent: Agent | None = None
    selected_stockpile: Stockpile | None = None

    while running:
        # limits FPS to 60
        # dt is delta time in seconds since last frame, used for framerate-
        # independent physics.
        dt = clock.tick(FPS) / 1000
        # poll for events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_1:
                    speed, paused = 1, False
                elif event.key == pygame.K_2:
                    speed, paused = 5, False
                elif event.key == pygame.K_3:
                    speed, paused = 20, False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                grid_pos = renderer.screen_to_grid(event.pos)
                if grid_pos is not None:
                    selected_agent = next(
                        (a for a in agents if a.pos == grid_pos), None
                    )
                    selected_stockpile = next(
                        (s for s in world.stockpiles if s.pos == grid_pos), None
                    )

        # RENDER YOUR GAME HERE

        if not paused:
            interval: float = 1.0 / (BASE_TICK_PER_SECOND * speed)
            accumulator += dt
            while accumulator >= interval:
                world.tick()
                for agent in agents:
                    agent.tick(world, ticks_count)

                ticks_count += 1
                accumulator -= interval

        # fill the screen and wipe away anything from last frame
        renderer.draw(
            world,
            agents,
            ticks_count,
            speed,
            paused,
            selected_agent,
            selected_stockpile,
        )

    pygame.quit()


if __name__ == "__main__":
    main()
