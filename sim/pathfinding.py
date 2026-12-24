from collections.abc import Iterable
from functools import partial

from sim.world import World


def heuristic(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def find_closest(
    origin: tuple[int, int],
    candidates: Iterable[tuple[int, int] | None],
) -> tuple[int, int] | None:
    valid = [pos for pos in candidates if pos is not None]
    if not valid:
        return None
    return min(valid, key=lambda pos: heuristic(origin, pos))


def is_adjacent(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return heuristic(a, b) <= 1


def greedy(
    world: World,
    origin: tuple[int, int],
    target: tuple[int, int],
    allow_partial: bool = False,
) -> list[tuple[int, int]]:

    if is_adjacent(origin, target):
        return []
    current = origin
    visited = set()
    path = []
    while current != target:
        if is_adjacent(current, target):
            return path
        visited.add(current)
        neighbors = world.get_walkable_neighbors(current)
        neighbors = [n for n in neighbors if not n in visited]
        if not neighbors:
            return path if allow_partial else []
        best_neighbor = min(neighbors, key=partial(heuristic, target))
        path.append(best_neighbor)
        current = best_neighbor

    return path
