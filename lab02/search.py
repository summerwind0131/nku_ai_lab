"""四方向网格。0 表示墙，正数表示进入该格的代价。坐标为 (行, 列)。"""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from math import hypot, inf
from random import Random


DEFAULT_SIZE = 15
DEFAULT_SEED = 0
DIRECTIONS = ((0, 1), (1, 0), (0, -1), (-1, 0))
Cell = tuple[int, int]


def make_map(size=DEFAULT_SIZE, seed=DEFAULT_SEED):
    rng = Random(seed)
    grid = [rng.choices((0, 1, 3, 5), weights=(18, 55, 16, 11), k=size)
            for _ in range(size)]
    start, goal = (size // 2, 0), (size // 2, size - 1)
    for r, c in (start, goal):
        grid[r][c] = 1
    return grid, start, goal


def neighbors(grid, cell):
    r, c = cell
    for dr, dc in DIRECTIONS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc]:
            yield (nr, nc), grid[nr][nc]


@dataclass
class Result:
    path: list[Cell]
    cost: int | None
    expanded: list[Cell]


def result(grid, parent, goal, expanded):
    path = []
    if goal not in parent:
        return Result(path, None, expanded)
    cell = goal
    while cell is not None:
        path.append(cell)
        cell = parent[cell]
    path.reverse()
    return Result(path, sum(grid[r][c] for r, c in path[1:]), expanded)


def bfs(grid, start, goal):
    queue = deque([start])
    parent = {start: None}
    expanded = []
    while queue:
        cell = queue.popleft()
        if cell == goal:
            break
        expanded.append(cell)
        for nxt, _ in neighbors(grid, cell):
            if nxt not in parent:
                parent[nxt] = cell
                queue.append(nxt)
    return result(grid, parent, goal, expanded)


def best_first(grid, start, goal, estimate):
    serial = count()
    queue = [(estimate(start), 0, next(serial), start)]
    best, parent, expanded = {start: 0}, {start: None}, []
    while queue:
        _, neg_g, _, cell = heappop(queue)
        g = -neg_g
        if g != best[cell]:
            continue
        if cell == goal:
            break
        expanded.append(cell)
        for nxt, weight in neighbors(grid, cell):
            new_g = g + weight
            if new_g < best.get(nxt, inf):
                best[nxt], parent[nxt] = new_g, cell
                heappush(queue, (new_g + estimate(nxt), -new_g, next(serial), nxt))
    return result(grid, parent, goal, expanded)


def dijkstra(grid, start, goal):
    return best_first(grid, start, goal, lambda cell: 0)


def astar(grid, start, goal, heuristic="manhattan", k=1.0):
    def estimate(cell):
        dr, dc = abs(cell[0] - goal[0]), abs(cell[1] - goal[1])
        return k * (hypot(dr, dc) if heuristic == "euclidean" else dr + dc)

    return best_first(grid, start, goal, estimate)
