import pygame

from config import (
    AGENT_COLOR,
    BG_HUD,
    GAME_TITLE,
    HIGHLIGHT_COLOR,
    HUD_WIDTH,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TILE_SIZE,
)
from sim.agent import Activity, Agent
from sim.world import ResourceKind, Stockpile, Terrain, World

TERRAIN_COLORS: dict[Terrain, tuple[int, int, int]] = {
    Terrain.GRASS: (92, 158, 76),
    Terrain.STEPPE: (154, 173, 89),
    Terrain.FOREST: (56, 110, 56),
    Terrain.DESERT: (214, 192, 126),
    Terrain.MOUNTAIN: (120, 120, 126),
    Terrain.WATER: (62, 128, 196),
}

RESOURCE_COLORS: dict[ResourceKind, tuple[int, int, int]] = {
    ResourceKind.BERRY: (214, 62, 74),
    ResourceKind.TREE: (34, 82, 42),
    ResourceKind.STONE: (150, 150, 158),
    ResourceKind.FISH: (110, 190, 230),
    ResourceKind.WATER: (62, 128, 196),
}

STOCKPILE_COLOR = (168, 126, 72)


class Renderer:
    def __init__(self, world: World) -> None:
        self.map_px_w = world.width * TILE_SIZE
        self.map_px_h = world.height * TILE_SIZE
        self.screen = pygame.display.set_mode(
            (self.map_px_w + HUD_WIDTH, self.map_px_h)
        )
        pygame.display.set_caption(GAME_TITLE)

        self.font = pygame.font.SysFont("consolas", 20)
        self.font_small = pygame.font.SysFont("consolas", 16)

    def screen_to_grid(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        mx, my = pos
        if 0 <= mx < self.map_px_w and 0 <= my < self.map_px_h:
            return (mx // TILE_SIZE, my // TILE_SIZE)
        return None

    def draw(
        self,
        world: World,
        agents: list[Agent],
        ticks_count: int,
        speed: int,
        paused: bool,
        selected_agent: Agent | None,
        selected_stockpile: Stockpile | None,
    ) -> None:
        self._draw_world(world)
        self._draw_agents(agents, selected_agent)
        self._draw_hud(
            ticks_count, speed, paused, selected_agent, selected_stockpile, world
        )
        self._draw_stockpiles(world.stockpiles, selected_stockpile)
        # flip() the display to put your work on screen
        pygame.display.flip()

    def _draw_world(self, world: World) -> None:
        for y, row in enumerate(world.grid):
            for x, tile in enumerate(row):
                rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                color = TERRAIN_COLORS.get(tile.terrain, (80, 80, 80))
                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, (0, 0, 0), rect, width=1)
                res = tile.resource
                if res is None or res.is_depleted or res.kind == ResourceKind.WATER:
                    continue
                center = rect.center
                res_color = RESOURCE_COLORS.get(res.kind, (80, 80, 80))
                match res.kind:
                    case ResourceKind.BERRY:
                        pygame.draw.circle(
                            self.screen, res_color, center, TILE_SIZE // 4
                        )
                    case ResourceKind.TREE:
                        pygame.draw.circle(
                            self.screen, res_color, center, TILE_SIZE // 3
                        )
                    case ResourceKind.STONE:
                        pygame.draw.circle(
                            self.screen, res_color, center, TILE_SIZE // 3
                        )

    def _draw_stockpiles(
        self, stockpiles: list[Stockpile], selected_stockpile: Stockpile | None
    ):

        for stockpile in stockpiles:
            # draw planned path for the selected stockpile (yes, this may be a feature!)
            if stockpile is selected_stockpile and stockpile.path:
                for px, py in stockpile.path:
                    p_center = (
                        px * TILE_SIZE + TILE_SIZE // 2,
                        py * TILE_SIZE + TILE_SIZE // 2,
                    )
                    pygame.draw.circle(self.screen, HIGHLIGHT_COLOR, p_center, 3)

            rect = pygame.Rect(
                stockpile.x * TILE_SIZE, stockpile.y * TILE_SIZE, TILE_SIZE, TILE_SIZE
            )
            pad = TILE_SIZE // 6
            inner = rect.inflate(-pad * 2, -pad * 2)
            pygame.draw.rect(self.screen, STOCKPILE_COLOR, inner)
            pygame.draw.rect(self.screen, (92, 64, 32), inner, width=2)

            if stockpile is selected_stockpile:
                pygame.draw.rect(self.screen, HIGHLIGHT_COLOR, inner, width=2)

    def _draw_agents(self, agents: list[Agent], selected_agent: Agent | None) -> None:
        for agent in agents:
            # draw planned path for the selected agent
            if agent is selected_agent and agent.path:
                for px, py in agent.path:
                    p_center = (
                        px * TILE_SIZE + TILE_SIZE // 2,
                        py * TILE_SIZE + TILE_SIZE // 2,
                    )
                    pygame.draw.circle(self.screen, HIGHLIGHT_COLOR, p_center, 3)

            cx = agent.x * TILE_SIZE + TILE_SIZE // 2
            cy = agent.y * TILE_SIZE + TILE_SIZE // 2
            color = AGENT_COLOR if agent.is_alive else (110, 110, 110)
            pygame.draw.circle(self.screen, color, (cx, cy), TILE_SIZE // 3)

            if agent is selected_agent:
                pygame.draw.circle(
                    self.screen, HIGHLIGHT_COLOR, (cx, cy), TILE_SIZE // 3 + 3, width=2
                )

    def _draw_hud(
        self,
        ticks_count: int,
        speed: int,
        paused: bool,
        selected_agent: Agent | None,
        selected_stockpile: Stockpile | None,
        world: World,
    ) -> None:
        hud_rect = pygame.Rect(self.map_px_w, 0, HUD_WIDTH, self.map_px_h)
        pygame.draw.rect(self.screen, BG_HUD, hud_rect)

        x = self.map_px_w + 16
        y = 16

        def line(text: str, color=TEXT_PRIMARY, small: bool = False) -> None:
            nonlocal y
            font = self.font_small if small else self.font
            surf = font.render(text, True, color)
            self.screen.blit(surf, (x, y))
            y += 22 if not small else 18

        status = "PAUSED" if paused else f"{speed}x"
        line(f"Tick: {ticks_count}")
        line(f"Speed: {status}", TEXT_MUTED)
        y += 8
        line("Controls:", TEXT_MUTED, small=True)
        line("SPACE: Pause/Resume", TEXT_MUTED, small=True)
        line("1 / 2 / 3: 1x / 5x / 20x", TEXT_MUTED, small=True)
        line("Click: Inspect agent", TEXT_MUTED, small=True)
        y += 16

        if selected_agent is None:
            line("No agent selected", TEXT_MUTED)

        else:
            line("Selected Agent")
            line(f"Activity:  {selected_agent.activity.value}", small=True)
            line(f"Pos:    {selected_agent.pos}", small=True)
            line(f"Target: {selected_agent.target_pos}", small=True)
            y += 8
            line(f"Health: {selected_agent.health}/100", small=True)
            line(f"Hunger: {selected_agent.hunger}/100", small=True)
            line(f"Thirst: {selected_agent.thirst}/100", small=True)
            line(f"Energy: {selected_agent.energy}/100", small=True)
            line(f"Inventory:", small=True)
            for key in selected_agent.inventory:
                line(f" - {key.value}: {selected_agent.inventory[key]}", small=True)
            y += 6
            line("Top Scores:", small=True)
            scores = selected_agent.activity_score(world)
            for act, val in sorted(
                scores.items(), key=lambda item: item[1], reverse=True
            )[:3]:
                line(f" {act.value}: {val:.2f}", TEXT_MUTED, small=True)

        y += 16
        if selected_stockpile is None:
            line("No stockpile selected", TEXT_MUTED)

        else:
            line("Stockpile")
            line(
                f"Berries: {world.stockpiles[0].storage.get(ResourceKind.BERRY, 0)}",
                small=True,
            )
            line(
                f"Wood: {world.stockpiles[0].storage.get(ResourceKind.TREE, 0)}",
                small=True,
            )
