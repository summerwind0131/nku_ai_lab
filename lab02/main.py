import tkinter as tk
from random import randrange
from time import perf_counter

from search import DEFAULT_SEED, DEFAULT_SIZE, astar, bfs, dijkstra, make_map


BG, PANEL, TILE, INK, MUTED = "#181818", "#202020", "#303030", "#f4f4f2", "#b8b8b5"
PATH, VISITED = "#ffe198", "#a6a9aa"
TERRAIN = {0: "#101010", 1: "#40534b", 3: "#786342", 5: "#365872"}
NAMES = {"BFS": "广度优先搜索", "Dijkstra": "最小代价搜索", "A*": "启发式搜索"}
DESCRIPTIONS = {"BFS": "逐层向外扩展，寻找步数最少的路线。",
                "Dijkstra": "从累计代价最低的格子继续搜索。",
                "A*": "用目标方向估计余下代价，引导搜索。"}
BRUSHES = {"草地 1": 1, "沙地 3": 3, "水域 5": 5, "墙": 0, "起点 S": "S", "终点 T": "T"}
FONT = "Microsoft YaHei UI"


def label(box, text, size=14, color=INK, bold=False, **kwargs):
    return tk.Label(box, text=text, bg=box["bg"], fg=color, anchor="w",
                    font=(FONT, -size, "bold" if bold else "normal"), **kwargs)


def button(box, text, command, primary=False):
    return tk.Button(box, text=text, command=command, bd=0, relief="flat", cursor="hand2",
                     bg=INK if primary else TILE, fg=BG if primary else INK,
                     activebackground="#d1d1cf" if primary else "#414141",
                     activeforeground=BG if primary else INK, padx=12, pady=7,
                     highlightthickness=0, font=(FONT, -14))


def field(box, value, width):
    return tk.Entry(box, textvariable=value, width=width, relief="flat", bg=TILE, fg=INK,
                    insertbackground=INK, font=(FONT, -16), justify="center")


def draw(canvas, grid, start, goal, answer=None):
    canvas.delete("all")
    w, h = canvas.winfo_width(), canvas.winfo_height()
    side = max(1, min((w - 16) // len(grid), (h - 16) // len(grid)))
    left = (w - side * len(grid)) // 2
    top = (h - side * len(grid)) // 2
    gap = 1 if side < 24 else 2
    for r, row in enumerate(grid):
        for c, terrain in enumerate(row):
            x, y = left + c * side, top + r * side
            canvas.create_rectangle(x, y, x + side - gap, y + side - gap,
                                    fill=TERRAIN[terrain], outline="")
    def center(cell):
        return (left + (cell[1] + .5) * side - .5, top + (cell[0] + .5) * side - .5)
    if answer:
        radius = max(1, side * .065)
        for cell in answer.expanded:
            x, y = center(cell)
            canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill=VISITED, outline="")
        if len(answer.path) > 1:
            canvas.create_line(*[center(cell) for cell in answer.path], fill=PATH,
                               width=max(2, side * .15), joinstyle="round", capstyle="round")
    for cell, name in [(start, "S"), (goal, "T")]:
        x, y = center(cell)
        rad = side * .39
        canvas.create_oval(x-rad, y-rad, x+rad, y+rad, fill=INK if name == "S" else PATH, outline="")
        canvas.create_text(x, y, text="S/T" if start == goal else name, fill=BG,
                           font=(FONT, -max(7, int(side * (.3 if start == goal else .42))), "bold"))
    return left, top, side


class App:
    def __init__(self, root):
        self.root = root
        root.title("启发式搜索实验室")
        root.geometry("1060x720")
        root.minsize(880, 660)
        root.configure(bg=BG)
        self.grid, self.start, self.goal = make_map()
        self.size = tk.StringVar(value=str(DEFAULT_SIZE))
        self.seed = tk.StringVar(value=str(DEFAULT_SEED))
        self.heuristic = tk.StringVar(value="曼哈顿")
        self.factor = tk.StringVar(value="1.0")
        self.brush = "墙"
        self.algorithm = None
        self.answer = None
        nav = tk.Frame(root, bg=BG)
        nav.pack(fill="x", padx=32, pady=(16, 8))
        label(nav, "AI  /  LAB 02", 16, bold=True).pack(side="left", padx=(0, 32))
        self.tabs = {}
        for key in ["主菜单", *NAMES]:
            tab = button(nav, key, lambda k=key: self.open(k))
            tab.pack(side="left", padx=(0, 4))
            self.tabs[key] = tab
        self.body = tk.Frame(root, bg=BG)
        self.body.pack(fill="both", expand=True, padx=32, pady=(8, 24))
        self.open("主菜单")

    def open(self, key):
        for widget in self.body.winfo_children():
            widget.destroy()
        for name, tab in self.tabs.items():
            tab.configure(bg=INK if name == key else PANEL, fg=BG if name == key else MUTED)
        self.algorithm = key
        self.answer = None
        if key == "主菜单":
            self.menu()
        else:
            self.workspace()

    def menu(self):
        label(self.body, "启发式搜索实验室", 36, bold=True).pack(anchor="w", pady=(8, 4))
        label(self.body, "选择算法，在同一张地形图上比较步数、代价与搜索范围。", 16, MUTED).pack(anchor="w")
        body = tk.Frame(self.body, bg=BG)
        body.pack(fill="both", expand=True, pady=(24, 0))
        choices = tk.Frame(body, bg=BG)
        choices.pack(side="left", fill="both", expand=True, padx=(0, 16))
        for i, key in enumerate(NAMES):
            row = tk.Frame(choices, bg=PANEL, padx=20, pady=12)
            row.pack(fill="both", expand=True, pady=(0, 8 if i < 2 else 0))
            label(row, f"{key}   {NAMES[key]}", 20, bold=True).pack(anchor="w")
            label(row, DESCRIPTIONS[key], 14, MUTED).pack(anchor="w", pady=(4, 8))
            button(row, "进入实验", lambda k=key: self.open(k)).pack(anchor="w")
        panel = tk.Frame(body, bg=PANEL, padx=16, pady=16)
        panel.pack(side="right", fill="both", expand=True)
        label(panel, "当前地图", 20, bold=True).pack(anchor="w")
        canvas = tk.Canvas(panel, bg=PANEL, width=320, height=240, highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        canvas.bind("<Configure>", lambda event: draw(canvas, self.grid, self.start, self.goal))
        label(panel, f"{len(self.grid)} × {len(self.grid)} 格   ·   S 起点   /   T 终点", 14, MUTED).pack(anchor="w")

    def workspace(self):
        header = tk.Frame(self.body, bg=BG)
        header.pack(fill="x", pady=(0, 12))
        label(header, self.algorithm, 30, bold=True).pack(side="left")
        label(header, NAMES[self.algorithm], 18, MUTED).pack(side="left", padx=12, anchor="s")
        side = tk.Frame(self.body, bg=PANEL, padx=16, pady=12, width=296)
        side.pack(side="right", fill="y", padx=(16, 0))
        side.pack_propagate(False)
        board = tk.Frame(self.body, bg=PANEL, padx=12, pady=12)
        board.pack(fill="both", expand=True)
        self.map_label = label(board, "", 16, bold=True)
        self.map_label.pack(anchor="w")
        self.canvas = tk.Canvas(board, width=320, height=320, bg=PANEL, highlightthickness=0, cursor="crosshair")
        self.canvas.pack(fill="both", expand=True, pady=8)
        self.canvas.bind("<Configure>", lambda event: self.redraw())
        self.canvas.bind("<Button-1>", self.paint)
        self.canvas.bind("<B1-Motion>", self.paint)
        label(board, "S 起点    T 终点    · 扩展格    ━ 路径", 14, MUTED).pack(anchor="w")
        label(side, "地图设置", 18, bold=True).pack(anchor="w")
        inputs = tk.Frame(side, bg=PANEL)
        inputs.pack(fill="x", pady=(8, 4))
        for name, var, width in [("边长", self.size, 4), ("种子", self.seed, 7)]:
            label(inputs, name).pack(side="left", padx=(0, 4))
            field(inputs, var, width).pack(side="left", padx=(0, 12), ipady=3)
        actions = tk.Frame(side, bg=PANEL)
        actions.pack(fill="x", pady=(0, 12))
        button(actions, "生成地图", self.generate).pack(side="left", padx=(0, 4))
        button(actions, "随机种子", self.randomize).pack(side="left")
        label(side, "地图画笔", 18, bold=True).pack(anchor="w")
        palette = tk.Frame(side, bg=PANEL)
        palette.pack(fill="x", pady=(4, 4))
        self.brush_buttons = {}
        for i, name in enumerate(BRUSHES):
            b = button(palette, name, lambda n=name: self.select_brush(n))
            b.grid(row=i//3, column=i%3, sticky="ew", padx=(0, 4), pady=(0, 4))
            if isinstance(BRUSHES[name], int):
                b.configure(bg=TERRAIN[BRUSHES[name]])
            self.brush_buttons[name] = b
        self.select_brush(self.brush)
        label(side, "点击或拖动格子绘制地形。", 12, MUTED).pack(anchor="w")
        if self.algorithm == "A*":
            row = tk.Frame(side, bg=PANEL)
            row.pack(fill="x", pady=(12, 0))
            for title, var, options in [("h", self.heuristic, ["曼哈顿", "欧氏"]),
                                         ("k", self.factor, ["0", "0.5", "1.0", "1.5", "2.0"])]:
                label(row, title).pack(side="left", padx=(0, 4))
                widget = tk.OptionMenu(row, var, *options, command=lambda _: self.clear())
                widget.config(bg=TILE, fg=INK, activebackground=TILE, activeforeground=INK,
                              bd=0, highlightthickness=0, font=(FONT, -14))
                widget.pack(side="left", padx=(0, 8))
        button(side, "运行搜索", self.solve, True).pack(fill="x", pady=(16, 12))
        self.results = label(side, "", 16, justify="left", wraplength=255)
        self.results.pack(anchor="w")
        self.clear()

    def select_brush(self, name):
        self.brush = name
        for key, b in self.brush_buttons.items():
            b.configure(relief="solid" if key == name else "flat", bd=1)

    def generate(self):
        try:
            n, seed = int(self.size.get()), int(self.seed.get())
            if not 5 <= n <= 40:
                raise ValueError
        except ValueError:
            self.results.configure(text="边长须为 5 到 40 的整数，种子须为整数。")
            return
        self.grid, self.start, self.goal = make_map(n, seed)
        self.clear()

    def randomize(self):
        self.seed.set(str(randrange(1000000)))
        self.generate()

    def paint(self, event):
        x, y, side = self.geometry
        cell = (event.y - y) // side, (event.x - x) // side
        r, c = cell
        if not (0 <= r < len(self.grid) and 0 <= c < len(self.grid)):
            return
        value = BRUSHES[self.brush]
        if value in ("S", "T"):
            if value == "S":
                self.start = cell
            else:
                self.goal = cell
            if self.grid[r][c] == 0:
                self.grid[r][c] = 1
        elif value != 0 or cell not in (self.start, self.goal):
            self.grid[r][c] = value
        self.clear()

    def redraw(self):
        self.geometry = draw(self.canvas, self.grid, self.start, self.goal, self.answer)
        self.map_label.configure(text=f"地形图   {len(self.grid)} × {len(self.grid)}")

    def clear(self):
        self.answer = None
        self.results.configure(text="待运行", fg=MUTED)
        self.redraw()

    def solve(self):
        start_time = perf_counter()
        if self.algorithm == "A*":
            h = "euclidean" if self.heuristic.get() == "欧氏" else "manhattan"
            self.answer = astar(self.grid, self.start, self.goal, h, float(self.factor.get()))
        else:
            solver = bfs if self.algorithm == "BFS" else dijkstra
            self.answer = solver(self.grid, self.start, self.goal)
        ms = (perf_counter() - start_time) * 1000
        answer = self.answer
        outcome = (f"{len(answer.path)-1} 步   /   地形代价 {answer.cost}" if answer.path
                   else "无可达路径，可编辑地图重试")
        self.results.configure(text=f"{outcome}\n扩展 {len(answer.expanded)} 次   ·   {ms:.3f} ms", fg=INK)
        self.redraw()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
