# Living World Sim

A 2D autonomous world simulation built in Python and Pygame to practice Object-Oriented Programming, data structures, and algorithms from the [Boot.dev](https://boot.dev) backend developer path.

The core simulation runs completely decoupled from Pygame. Pygame acts strictly as a visualization and input layer over the underlying world state.

## Project Structure

```text
living-world-sim/
├── main.py              # Entry point, Pygame loop, speed controls (1x / 5x / 20x)
├── config.py            # Grid dimensions, tick rate, need decay rates, thresholds
├── sim/
│   ├── __init__.py
│   ├── world.py         # Grid, resource nodes, regeneration, spatial entity lookup
│   ├── agent.py         # NPC state machine, needs, utility scoring, inventory
│   ├── pathfinding.py   # Greedy movement & A* pathfinder
│   └── clock.py         # Simulation tick counter, day/night cycle, event log
├── render/
│   ├── __init__.py
│   └── renderer.py      # Renders grid tiles, agents, and click-to-inspect HUD
└── tests/
    └── test_sim.py      # Headless simulation tests (no Pygame required)

```

## Roadmap

### Milestone 1 — World Grid & Resource Regeneration (Headless)

- Build a 2D grid storing terrain and harvestable resource nodes (berry bushes, trees, water).
- Implement deterministic resource regeneration per simulation tick.
- Verify via CLI / unit tests that resources deplete and regrow over time.

### Milestone 2 — Autonomous Agent & Needs System (Headless)

- Define the `Agent` class with internal needs (`hunger`, `thirst`, `energy`) that decay every tick.
- Implement utility scoring to select states (`Enum`: `SEEK_FOOD`, `SEEK_WATER`, `CHOP_WOOD`, `EXPLORE`).
- Implement greedy pathfinding toward the nearest valid resource, locking onto a target until reached or depleted.

### Milestone 3 — Pygame Visualization & Inspector HUD

- Render the grid and agents in Pygame using a fixed-timestep simulation loop.
- Add simulation speed controls (`Pause`, `1x`, `5x`, `20x`).
- Add a click-to-inspect HUD displaying the selected agent's current state, need levels, target, and inventory.

### Milestone 4 — Multi-Agent Economy & Day/Night Cycle

- Spawn 10–15 agents with distinct roles (e.g., Foragers, Woodcutters) and a shared central stockpile.
- Add resource claiming/reservation so agents distribute across available nodes instead of clumping.
- Introduce a day/night cycle in `clock.py` where agents rest at night to recover energy.

### Milestone 5 — Player Presence & World Impact

- Add a player-controlled character able to move, harvest resources, and deposit into or take from the stockpile.
- Observe how autonomous agents dynamically re-score needs and adapt to player-driven scarcity or abundance.

### Bonus

- Elevation and hydrology?
- dikstra and A\* pathfinding
- smooth movement with agent moving on terrain no per tile

## Fixes

- all resources should be gathered one tile away from target_location (is_adjacent())
- weight in resource stack size before commiting
- explore toward a random point rather than just next square
- exploring could gather nearby resources
- add colision check to avoid having two agent in the same tile?
- resource gatherer should check other gatherer target to ensure different target.
