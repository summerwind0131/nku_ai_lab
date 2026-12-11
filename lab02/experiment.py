"""在同一张地图上复现实验。例：python experiment.py compare"""

import argparse
import time
from statistics import mean

from search import DEFAULT_SEED, DEFAULT_SIZE, astar, bfs, dijkstra, make_map


def measure(solver):
    times = []
    for _ in range(9):
        before = time.time()
        answer = solver()
        times.append(time.time() - before)
    return answer, sorted(times)[:3]


def main():
    parser = argparse.ArgumentParser(description="Four-direction terrain search")
    parser.add_argument("mode", choices=("bfs", "dijkstra", "astar", "compare", "all"),
                        nargs="?", default="all")
    parser.add_argument("--size", type=int, choices=range(5, 41), metavar="5..40", default=DEFAULT_SIZE)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    grid, start, goal = make_map(args.size, args.seed)
    walls = sum(row.count(0) for row in grid)
    total = args.size ** 2
    print(f"Grid {args.size}x{args.size} | seed {args.seed} | walls {walls}/{total} "
          f"({walls / total:.2%}) | open {total - walls}")
    print(f"Start {start} -> goal {goal} | entry cost 1/3/5 | four directions")
    print("Timing: seconds, mean of fastest 3 of 9; expanded excludes goal.")
    solvers = {"bfs": bfs, "dijkstra": dijkstra, "astar": astar}
    for name, solver in solvers.items():
        if args.mode in (name, "all"):
            res, best = measure(lambda: solver(grid, start, goal))
            steps = len(res.path) - 1 if res.path else "unreachable"
            print(f"\n{name.upper()} | steps {steps} | terrain cost {res.cost} | expanded {len(res.expanded)}")
            print(f"Fastest 3 (s): {'  '.join(f'{t:.9f}' for t in best)}")
            print(f"Mean (s): {mean(best):.9f}")
            for index in range(0, len(res.path), 7):
                print("  " + " -> ".join(f"{r},{c}" for r, c in res.path[index:index + 7]))
    if args.mode in ("compare", "all"):
        print("\nheuristic     k     steps  cost  expanded    mean (s)")
        for h, k in [("manhattan", 1), ("euclidean", 1), ("manhattan", 0),
                     ("manhattan", .5), ("manhattan", 1.5), ("manhattan", 2)]:
            res, best = measure(lambda: astar(grid, start, goal, h, k))
            steps = str(len(res.path) - 1) if res.path else "--"
            cost = str(res.cost) if res.path else "--"
            print(f"{h:11} {k:4.1f} {steps:>8} {cost:>5} {len(res.expanded):9d} {mean(best):11.9f}")


if __name__ == "__main__":
    main()
