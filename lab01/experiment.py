"""实验一实测：默认运行全部项目，也可用位置参数选择单项。"""

import argparse
import platform

from solvers import jugs, puzzle8, queens, river


JUG_PARAMS = (3, 5, 4)
PUZZLE_START = (1, 2, 3, 4, 7, 5, 0, 6, 8)


def print_result(title, parameters, result, count_label=None):
    print(f"\n=== {title} ===")
    print(parameters)
    print(f"路径步数：{len(result.path) - 1}；扩展节点：{result.expanded}；耗时：{result.elapsed_ms:.6f} ms")
    if count_label:
        print(f"{count_label}：{result.solution_count}")
    for step, (action, state) in enumerate(result.path):
        print(f"{step:02d}  {action or '初始状态'}  ->  {state}")


def print_growth(results):
    print("\n=== N 皇后规模增长：n = 4～8 ===")
    print("列：n、解数、扩展节点、耗时、相邻规模节点倍率、完整布局数、剪枝率")
    print(f"{'n':>2} {'solutions':>9} {'expanded':>9} {'ms':>12} {'ratio':>8} {'n^n':>10} {'pruned%':>9}")
    previous = None
    for n, result in results:
        ratio = f"{result.expanded / previous:.3f}" if previous is not None else "--"
        # 扩展节点不包含完整解，故用同口径的未剪枝树作比较。
        unpruned = sum(n ** depth for depth in range(n))
        pruned = 100 * (1 - result.expanded / unpruned)
        print(f"{n:2d} {result.solution_count:9d} {result.expanded:9d} {result.elapsed_ms:12.6f} "
              f"{ratio:>8} {n ** n:10d} {pruned:9.3f}")
        previous = result.expanded
    print("剪枝率 = 1 - 实测扩展节点 / (1 + n + ... + n^(n-1))。")
    print("n^n 是完整布局数，不能直接与非目标扩展节点相除来计算剪枝率。")


def print_comparison(first):
    reverse_order = tuple(reversed(jugs.OPERATIONS))
    second = jugs.solve(*JUG_PARAMS, order=reverse_order)
    print("\n=== 对比实验：水杯操作枚举顺序 ===")
    print(f"A 杯={JUG_PARAMS[0]} L，B 杯={JUG_PARAMS[1]} L，目标={JUG_PARAMS[2]} L；初始状态=(0, 0)")
    print("顺序 1：" + " → ".join(jugs.OPERATIONS))
    print("顺序 2：" + " → ".join(reverse_order))
    print(f"{'order':>5} {'steps':>7} {'expanded':>10} {'ms':>12}")
    for index, result in enumerate((first, second), 1):
        print(f"{index:5d} {len(result.path) - 1:7d} {result.expanded:10d} {result.elapsed_ms:12.6f}")
        print("操作路径：" + " → ".join(action for action, _ in result.path[1:]))
    print(f"路径是否相同：{'是' if first.path == second.path else '否'}")
    print("每组只计时一次；微小耗时会受系统调度影响，应结合扩展节点数分析。")


def main():
    parser = argparse.ArgumentParser(description="实验一命令行实测，直接复用 solvers 中的算法。")
    parser.add_argument("section", nargs="?", default="all",
                        choices=("all", "river", "jugs", "queens", "puzzle8", "growth", "compare"),
                        help="默认 all；growth 为 N 皇后规模增长，compare 为水杯顺序对比")
    section = parser.parse_args().section
    print(f"实测环境：Python {platform.python_version()} / {platform.platform()}")
    print("扩展节点：展开后继的状态数，包含根节点，不包含目标节点。")
    print("耗时直接使用求解器内部计时，不包含打印；N 皇后计时包含全部解的枚举。")

    if section in ("all", "river"):
        print_result("农夫过河", f"初始状态={river.START}；目标状态={river.GOAL}",
                     river.solve(), "全部最短解数")
    if section in ("all", "jugs", "compare"):
        jug_result = jugs.solve(*JUG_PARAMS)
        if section != "compare":
            print_result("水杯问题", f"A 杯={JUG_PARAMS[0]} L，B 杯={JUG_PARAMS[1]} L，目标={JUG_PARAMS[2]} L",
                         jug_result)
    if section in ("all", "queens", "growth"):
        sizes = (8,) if section == "queens" else range(4, 9)
        queen_results = [(n, queens.solve(n)) for n in sizes]
        if section != "growth":
            print_result("N 皇后", "n=8；向量表示每行皇后所在列，列号从 1 开始；以下为第一个解的路径。",
                         queen_results[-1][1], "全部解数（不合并对称解）")
        if section != "queens":
            print_growth(queen_results)
    if section in ("all", "puzzle8"):
        print_result("八数码", f"初始状态={PUZZLE_START}；目标状态={puzzle8.GOAL}；0 表示空格。",
                     puzzle8.solve(PUZZLE_START))
    if section in ("all", "compare"):
        print_comparison(jug_result)


if __name__ == "__main__":
    main()
