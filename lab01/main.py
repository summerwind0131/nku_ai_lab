import tkinter as tk
from math import gcd
from tkinter import ttk

from solvers import jugs, puzzle8, queens, river


BG = "#181818"
SURFACE = "#1F1F1F"
RAISED = "#272727"
LINE = "#313131"
TEXT = "#FFFFFF"
MUTED = "#A3A3A3"
ERROR = "#E9A5A5"
FONT = "Microsoft YaHei UI"

GAMES = {
    "river": ("农夫过河", "让农夫、狼、羊和菜安全抵达对岸。", "广度优先搜索", river.START),
    "jugs": ("水杯问题", "设置杯子容量，量出指定的水量。", "广度优先搜索", (0, 0)),
    "queens": ("N 皇后", "在棋盘上放置互不攻击的皇后。", "回溯搜索", ()),
    "puzzle8": ("八数码", "移动数字方块，恢复指定的目标布局。", "广度优先搜索",
                (1, 2, 3, 4, 7, 5, 0, 6, 8)),
}
RULES = {
    "river": "农夫每次最多带一个对象过河。\n农夫不在场时：\n狼不能与羊独处；\n羊不能与菜独处。",
    "jugs": "可以装满、倒空或互相倒水。\n互倒时，直到倒出杯为空，\n或接收杯已满。\n任意一杯达到 {target} 升即成功。",
    "queens": "逐行点击格子，放置八枚皇后。\n每行一枚，不能同列或同对角线。\n放置遇到困难时，可撤回上一枚。",
    "puzzle8": "点击空格旁的数字进行移动。\n也可用方向按钮移动空格。\n目标布局：\n1  2  3\n4  □  5\n6  7  8",
}


def label(parent, text, size=14, color=TEXT, bold=False, **kwargs):
    return tk.Label(parent, text=text, bg=parent["bg"], fg=color,
                    font=(FONT, -size, "bold" if bold else "normal"), **kwargs)


class LabApp:
    def __init__(self, root):
        self.root = root
        self.jug_params = (3, 5, 4)
        self.jug_inputs = [tk.StringVar(root, str(v)) for v in self.jug_params]
        self.puzzle_inputs = [tk.StringVar(root, str(v)) for v in GAMES["puzzle8"][3]]
        root.title("状态空间实验室 · 实验一")
        root.geometry("1160x820")
        root.minsize(1000, 760)
        root.configure(bg=BG)

        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TButton", font=(FONT, -14), padding=(12, 8), background=RAISED,
                        foreground=TEXT, borderwidth=0, focuscolor=TEXT, focusthickness=1)
        style.map("TButton", background=[("pressed", LINE), ("active", LINE)],
                  foreground=[("disabled", MUTED)])
        style.configure("Primary.TButton", background=TEXT, foreground=BG)
        style.map("Primary.TButton", background=[("pressed", "#9B9B9B"), ("active", "#D4D4D4")])
        style.configure("Nav.TButton", background=SURFACE, foreground=MUTED)
        style.map("Nav.TButton", foreground=[("active", TEXT)], background=[("active", RAISED)])
        style.configure("Selected.Nav.TButton", background=LINE, foreground=TEXT)
        style.configure("Vertical.TScrollbar", background=LINE, troughcolor=SURFACE,
                        bordercolor=SURFACE, lightcolor=LINE, darkcolor=LINE,
                        arrowcolor=MUTED, borderwidth=0, arrowsize=12)
        style.map("Vertical.TScrollbar", background=[("active", MUTED), ("pressed", MUTED)])
        style.configure("TEntry", fieldbackground=RAISED, foreground=TEXT, insertcolor=TEXT,
                        bordercolor=LINE, lightcolor=LINE, darkcolor=LINE, padding=12)
        for option in ("bordercolor", "lightcolor", "darkcolor"):
            style.map("TEntry", **{option: [("focus", TEXT)]})

        nav = tk.Frame(root, bg=SURFACE, padx=16, pady=12)
        nav.pack(fill="x", padx=32, pady=(24, 0))
        label(nav, "AI  /  LAB 01", 16, bold=True).pack(side="left", padx=(8, 32))
        self.nav_buttons = {}
        for key, title in [("home", "实验概览")] + [(k, v[0]) for k, v in GAMES.items()]:
            button = ttk.Button(nav, text=title, style="Nav.TButton",
                                command=lambda k=key: self.show_menu() if k == "home" else self.show_game(k))
            button.pack(side="left", padx=4)
            self.nav_buttons[key] = button

        footer = tk.Frame(root, bg=BG)
        footer.pack(side="bottom", fill="x", padx=32, pady=(12, 16))
        label(footer, "人工智能技术实验", 12, MUTED).pack(side="left")
        label(footer, "状态 · 操作 · 搜索路径", 12, MUTED).pack(side="right")
        self.content = tk.Frame(root, bg=BG)
        self.content.pack(fill="both", expand=True, padx=32, pady=(24, 0))
        self.show_menu()

    def clear_page(self, active):
        for widget in self.content.winfo_children():
            widget.destroy()
        for key, button in self.nav_buttons.items():
            button.configure(style="Selected.Nav.TButton" if key == active else "Nav.TButton")

    def show_menu(self):
        self.clear_page("home")
        label(self.content, "状态空间实验室", 36, bold=True).pack(anchor="w")
        label(self.content, "选择一个经典问题，动手探索从初始状态到目标的每一步。", 16, MUTED).pack(
            anchor="w", pady=(8, 24))
        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="both", expand=True)
        for index in range(2):
            cards.columnconfigure(index, weight=1, uniform="cards")
            cards.rowconfigure(index, weight=1, uniform="cards")
        for index, (key, (title, description, algorithm, initial)) in enumerate(GAMES.items()):
            card = tk.Frame(cards, bg=SURFACE, padx=24, pady=16)
            card.grid(row=index // 2, column=index % 2, sticky="nsew",
                      padx=(0, 8) if index % 2 == 0 else (8, 0),
                      pady=(0, 8) if index < 2 else (8, 0))
            heading = tk.Frame(card, bg=SURFACE)
            heading.pack(fill="x")
            label(heading, title, 24, bold=True).pack(side="left")
            label(heading, f"0{index + 1}", 14, MUTED).pack(side="right")
            label(card, description, 14, MUTED).pack(anchor="w", pady=(8, 0))
            actions = tk.Frame(card, bg=SURFACE)
            actions.pack(side="bottom", fill="x", pady=(8, 0))
            label(actions, algorithm, 12, MUTED).pack(side="left")
            ttk.Button(actions, text="进入游戏  →", command=lambda k=key: self.show_game(k)).pack(side="right")
            preview = tk.Canvas(card, bg=SURFACE, height=88, highlightthickness=0)
            preview.pack(fill="both", expand=True, pady=(8, 0))
            state = (2, 4, 1, 3) if key == "queens" else (2, 5) if key == "jugs" else initial
            preview.bind("<Configure>", lambda event, k=key, s=state:
                         self.draw_scene(event.widget, k, s, small=True))

    def show_game(self, game):
        if game in ("jugs", "puzzle8"):
            self.show_setup(game)
        else:
            self.start_game(game, GAMES[game][3])

    def show_setup(self, game):
        self.clear_page(game)
        label(self.content, GAMES[game][0], 30, bold=True).pack(anchor="w")
        label(self.content, "设置初始条件，开始探索新的解法。", 16, MUTED).pack(anchor="w", pady=(8, 24))
        body = tk.Frame(self.content, bg=BG)
        body.pack(fill="both", expand=True)
        guide = tk.Frame(body, bg=SURFACE, width=300, padx=24, pady=24)
        guide.pack(side="right", fill="y", padx=(16, 0))
        guide.pack_propagate(False)
        panel = tk.Frame(body, bg=SURFACE, padx=32, pady=24)
        panel.pack(side="left", fill="both", expand=True)
        label(panel, "本局设置", 24, bold=True).pack(anchor="w")
        if game == "jugs":
            label(panel, "输入整数水量，容量单位为升。", 14, MUTED).pack(anchor="w", pady=(8, 32))
            fields = tk.Frame(panel, bg=SURFACE)
            fields.pack(fill="x")
            for index, title in enumerate(("A 杯容量", "B 杯容量", "目标水量")):
                fields.columnconfigure(index, weight=1, uniform="inputs")
                field = tk.Frame(fields, bg=SURFACE)
                field.grid(row=0, column=index, sticky="ew", padx=(0, 12) if index < 2 else 0)
                label(field, title, 16).pack(anchor="w", pady=(0, 12))
                entry = ttk.Entry(field, textvariable=self.jug_inputs[index], width=5,
                                  font=(FONT, -24), justify="center")
                entry.pack(fill="x")
                entry.bind("<Return>", lambda event: self.submit_setup(game))
            label(panel, "容量大于 0；目标水量可为 0。", 14, MUTED).pack(anchor="w", pady=(16, 0))
            label(guide, "如何开始", 18, bold=True).pack(anchor="w")
            label(guide, "01  设置两只杯子的容量\n\n02  指定要量出的水量\n\n03  点击开始，检查是否有解",
                  14, MUTED, wraplength=248, justify="left").pack(anchor="w", pady=(24, 32))
            label(guide, "目标规则", 16, bold=True).pack(anchor="w")
            label(guide, "让其中一杯达到目标水量。\n两只杯子均从空杯开始。", 14, MUTED,
                  wraplength=248, justify="left").pack(anchor="w", pady=(12, 0))
        else:
            label(panel, "填入 0～8，每个数字使用一次；0 表示空格。", 14, MUTED).pack(anchor="w", pady=(8, 24))
            fields = tk.Frame(panel, bg=SURFACE)
            fields.pack()
            for index, value in enumerate(self.puzzle_inputs):
                cell = tk.Frame(fields, bg=SURFACE, width=80, height=80)
                cell.grid(row=index // 3, column=index % 3, padx=4, pady=4)
                cell.pack_propagate(False)
                entry = ttk.Entry(cell, textvariable=value, font=(FONT, -30), justify="center", width=2)
                entry.pack(fill="both", expand=True)
                entry.bind("<Return>", lambda event: self.submit_setup(game))
            label(guide, "目标布局", 18, bold=True).pack(anchor="w")
            label(guide, "把数字移动到下方的位置。", 14, MUTED).pack(anchor="w", pady=(12, 16))
            goal = tk.Canvas(guide, bg=SURFACE, height=240, highlightthickness=0)
            goal.pack(fill="x")
            goal.bind("<Configure>", lambda event: self.draw_scene(event.widget, "puzzle8", puzzle8.GOAL))
            label(guide, "开始前检查", 16, bold=True).pack(anchor="w", pady=(24, 12))
            label(guide, "先检查数字是否完整，\n再判断能否到达目标布局。\n无解时，可直接修改输入。",
                  14, MUTED, wraplength=248, justify="left").pack(anchor="w")
        actions = tk.Frame(panel, bg=SURFACE)
        actions.pack(side="bottom", fill="x", pady=(16, 0))
        ttk.Button(actions, text="使用默认参数" if game == "jugs" else "使用默认布局",
                   command=lambda: self.restore_defaults(game)).pack(side="left")
        ttk.Button(actions, text="开始游戏", style="Primary.TButton",
                   command=lambda: self.submit_setup(game)).pack(side="right")
        self.setup_error = label(panel, "", 14, ERROR, justify="left", anchor="w")
        self.setup_error.pack(side="bottom", fill="x", pady=(16, 0))
        self.setup_error.bind("<Configure>", lambda event: self.setup_error.configure(wraplength=event.width))

    def restore_defaults(self, game):
        fields = self.jug_inputs if game == "jugs" else self.puzzle_inputs
        values = (3, 5, 4) if game == "jugs" else GAMES["puzzle8"][3]
        for field, value in zip(fields, values):
            field.set(str(value))
        self.setup_error.configure(text="")

    def submit_setup(self, game):
        fields = self.jug_inputs if game == "jugs" else self.puzzle_inputs
        try:
            values = tuple(int(field.get()) for field in fields)
        except ValueError:
            self.setup_error.configure(text="请填写三个整数水量。" if game == "jugs"
                                       else "请在每个格子里填写一个 0～8 的整数。")
            return
        try:
            if game == "jugs":
                cap_a, cap_b, target = values
                if not jugs.is_solvable(*values):
                    if target > max(cap_a, cap_b):
                        raise ValueError("目标水量超过了较大杯的容量，请修改参数。")
                    raise ValueError(f"当前参数无解：两杯容量的最大公约数为 {gcd(cap_a, cap_b)}，"
                                     f"无法量出 {target} 升。请修改参数。")
                self.jug_params = values
                initial = (0, 0)
            else:
                if any(value not in range(9) for value in values):
                    raise ValueError("数字必须在 0～8 之间，0 表示空格。")
                repeated = [str(v) for v in range(9) if values.count(v) > 1]
                if repeated:
                    missing = [str(v) for v in range(9) if v not in values]
                    raise ValueError(f"数字 {'、'.join(repeated)} 重复；缺少 {'、'.join(missing)}。请修改布局。")
                if not puzzle8.is_solvable(values):
                    raise ValueError("当前布局无法到达目标状态，请调整数字位置。")
                initial = values
        except ValueError as error:
            self.setup_error.configure(text=str(error))
            return
        self.start_game(game, initial)

    def start_game(self, game, initial):
        self.clear_page(game)
        self.game = game
        self.initial = initial
        self.state = initial
        self.steps = 0
        self.history = []
        title, _, algorithm, _ = GAMES[game]
        heading = tk.Frame(self.content, bg=BG)
        heading.pack(fill="x", pady=(0, 24))
        label(heading, title, 30, bold=True).pack(side="left")
        if game in ("jugs", "puzzle8"):
            ttk.Button(heading, text="更换关卡", command=lambda: self.show_setup(game)).pack(
                side="right", padx=(16, 0))
        label(heading, algorithm, 14, MUTED).pack(side="right")
        body = tk.Frame(self.content, bg=BG)
        body.pack(fill="both", expand=True)
        side = tk.Frame(body, bg=SURFACE, width=300, padx=24, pady=24)
        side.pack(side="right", fill="y", padx=(16, 0))
        side.pack_propagate(False)
        arena = tk.Frame(body, bg=SURFACE, padx=24, pady=24)
        arena.pack(side="left", fill="both", expand=True)
        info = tk.Frame(arena, bg=SURFACE)
        info.pack(fill="x")
        state_title = "当前棋盘" if game in ("queens", "puzzle8") else "当前状态"
        if game == "jugs":
            state_title = f"目标水量  {self.jug_params[2]} 升"
        label(info, state_title, 16, bold=True).pack(side="left")
        self.counter = label(info, "步数  00", 14, MUTED)
        self.counter.pack(side="right")
        self.board = tk.Canvas(arena, bg=SURFACE, highlightthickness=0)
        self.board.pack(fill="both", expand=True, pady=16)
        self.board.bind("<Configure>", lambda event: self.draw_scene(
            self.board, self.game, self.state, capacities=self.jug_params[:2]))
        self.board.bind("<Button-1>", self.board_click)
        self.message = label(arena, "", 14, MUTED, anchor="w", justify="left", wraplength=480)
        self.message.pack(fill="x", pady=(0, 16))
        toolbar = tk.Frame(arena, bg=SURFACE)
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="重新开始", command=self.reset).pack(side="left")
        ttk.Button(toolbar, text="看答案", style="Primary.TButton", command=self.show_answer).pack(side="right")
        label(side, "玩法说明", 18, bold=True).pack(anchor="w")
        label(side, RULES[game].format(target=self.jug_params[2]), 14, MUTED,
              wraplength=248, justify="left").pack(anchor="w", pady=(12, 24))
        label(side, "操作", 16, bold=True).pack(anchor="w", pady=(0, 12))
        controls = tk.Frame(side, bg=SURFACE)
        controls.pack(fill="x")
        actions = {
            "river": [("独自过河", None), ("带狼过河", 1), ("带羊过河", 2), ("带菜过河", 3)],
            "jugs": [(a, a) for a in jugs.OPERATIONS],
            "queens": [("撤回上一枚", "undo")],
            "puzzle8": [(a, a) for a, _, _ in puzzle8.DIRECTIONS],
        }[game]
        for index, (text, action) in enumerate(actions):
            controls.columnconfigure(index % 2, weight=1)
            ttk.Button(controls, text=text, command=lambda a=action: self.move(a)).grid(
                row=index // 2, column=index % 2, sticky="ew", padx=(0, 4), pady=(0, 8))
        label(side, "求解记录", 16, bold=True).pack(anchor="w", pady=(24, 12))
        result = tk.Frame(side, bg=SURFACE)
        result.pack(fill="both", expand=True)
        self.answer = tk.Text(result, bg=SURFACE, fg=MUTED, font=(FONT, -12), width=1, height=5,
                              relief="flat", wrap="word", cursor="arrow", selectbackground=LINE,
                              padx=0, pady=0)
        scrollbar = ttk.Scrollbar(result, orient="vertical", command=self.answer.yview)
        scrollbar.pack(side="right", fill="y")
        self.answer.pack(side="left", fill="both", expand=True)
        self.answer.configure(yscrollcommand=scrollbar.set)
        self.set_answer("点击「看答案」，查看本局初始状态的完整解路径及运行数据。")
        self.refresh("点击棋盘，开始放置或移动。" if game in ("queens", "puzzle8")
                     else "选择右侧操作，开始探索。")

    def set_answer(self, text):
        self.answer.configure(state="normal")
        self.answer.delete("1.0", "end")
        self.answer.insert("1.0", text)
        self.answer.configure(state="disabled")

    def refresh(self, text):
        self.counter.configure(text=f"步数  {self.steps:02d}")
        self.message.configure(text=f"已达成目标，共 {self.steps} 步。" if self.won() else text)
        self.draw_scene(self.board, self.game, self.state, capacities=self.jug_params[:2])

    def reset(self):
        self.state = self.initial
        self.steps = 0
        self.history.clear()
        self.set_answer("点击「看答案」，查看本局初始状态的完整解路径及运行数据。")
        self.refresh("已重置，可以重新尝试。")

    def won(self):
        return {
            "river": self.state == river.GOAL,
            "jugs": self.jug_params[2] in self.state,
            "queens": len(self.state) == 8,
            "puzzle8": self.state == puzzle8.GOAL,
        }[self.game]

    def move(self, action):
        if action == "undo":
            if self.history:
                self.state = self.history.pop()
                self.steps -= 1
                self.refresh("已撤回上一枚皇后。")
            else:
                self.message.configure(text="棋盘上还没有皇后，请从第一行开始。")
            return
        if self.won():
            self.message.configure(text="已达成目标，点击「重新开始」再试一局。")
            return
        if self.game == "river":
            action = dict(river.PASSENGERS)[action] + ("去右岸" if self.state[0] == 0 else "回左岸")
            options = river.moves(self.state)
        elif self.game == "jugs":
            options = jugs.moves(self.state, *self.jug_params[:2])
        elif self.game == "queens":
            action = f"第 {len(self.state) + 1} 行放第 {action} 列"
            options = queens.moves(self.state, 8)
        else:
            options = puzzle8.moves(self.state)
        for name, next_state in options:
            if name == action:
                self.history.append(self.state)
                self.state = next_state
                self.steps += 1
                self.refresh(action)
                return
        self.message.configure(text={
            "river": "这次过河不安全，或携带对象不在同一岸，请换一个选择。",
            "jugs": "这个操作不会改变水量，请选择其他操作。",
            "queens": "这个位置与已有皇后冲突，请换一列或撤回。",
            "puzzle8": "空格已到达边缘，请换一个方向。",
        }[self.game])

    def board_click(self, event):
        if self.game not in ("queens", "puzzle8"):
            return
        x, y, cell, n = self.board_geometry(self.board, self.game)
        col, row = int((event.x - x) // cell), int((event.y - y) // cell)
        if not (0 <= row < n and 0 <= col < n):
            return
        if self.game == "queens":
            if row != len(self.state):
                self.message.configure(text="已完成八枚皇后的放置。" if self.won()
                                       else f"请在第 {len(self.state) + 1} 行放置皇后。")
                return
            self.move(col + 1)
        else:
            clicked = row * 3 + col
            for action, next_state in puzzle8.moves(self.state):
                if next_state[clicked] == 0:
                    self.move(action)
                    return
            self.message.configure(text="这里是空格，请点击它旁边的数字。" if self.state[clicked] == 0
                                   else "请选择与空格上下或左右相邻的数字。")

    def show_answer(self):
        if self.game == "river":
            result = river.solve()
        elif self.game == "jugs":
            result = jugs.solve(*self.jug_params)
        elif self.game == "queens":
            result = queens.solve()
        else:
            result = puzzle8.solve(self.initial)
        lines = ["本局初始状态的求解结果", f"路径长度  {len(result.path) - 1} 步",
                 f"扩展节点  {result.expanded}", f"运行耗时  {result.elapsed_ms:.3f} ms"]
        if self.game != "jugs":
            count_title = "全部解" if self.game == "queens" else "最短解"
            lines.append(f"{count_title}数量  {result.solution_count}")
        lines.append("")
        for index, (action, state) in enumerate(result.path):
            lines.extend((f"{index:02d}  {action or '初始状态'}", str(state), ""))
        self.set_answer("\n".join(lines))
        self.message.configure(text="完整解路径已显示在右侧，可向下滚动查看。")

    @staticmethod
    def board_geometry(canvas, game, small=False):
        width, height = canvas.winfo_width(), canvas.winfo_height()
        n = (4 if small else 8) if game == "queens" else 3
        size = max(1, min(width - 32, height - (8 if small else 32), 400))
        return (width - size) / 2, (height - size) / 2, size / n, n

    def draw_scene(self, canvas, game, state, small=False, capacities=(3, 5)):
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 10 or height < 10:
            return
        if game in ("queens", "puzzle8"):
            x, y, cell, n = self.board_geometry(canvas, game, small)
            for row in range(n):
                for col in range(n):
                    left, top = x + col * cell, y + row * cell
                    value = state[row * n + col] if game == "puzzle8" else 0
                    fill = ("#D4D4D4" if (row + col) % 2 == 0 else LINE) if game == "queens" else (
                        RAISED if value else BG)
                    gap = 2 if game == "puzzle8" else 0
                    canvas.create_rectangle(left + gap, top + gap, left + cell - gap, top + cell - gap,
                                            fill=fill, outline=SURFACE, width=1)
                    cx, cy = left + cell / 2, top + cell / 2
                    if game == "puzzle8" and value:
                        canvas.create_text(cx, cy, text=value, fill=TEXT, font=(FONT, -14 if small else -36, "bold"))
                    elif game == "queens" and row < len(state) and state[row] == col + 1:
                        radius = cell * .24
                        canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                                           fill=BG if (row + col) % 2 == 0 else TEXT, outline="")
            if game == "queens" and not small:
                if len(state) < 8:
                    top = y + len(state) * cell
                    canvas.create_rectangle(x, top, x + n * cell, top + cell, outline=TEXT, width=2)
                for index in range(n):
                    canvas.create_text(x + (index + .5) * cell, y - 12, text=index + 1,
                                       fill=MUTED, font=(FONT, -12))
                    canvas.create_text(x - 12, y + (index + .5) * cell, text=index + 1,
                                       fill=MUTED, font=(FONT, -12))
        elif game == "jugs":
            cup_height = min(height - 40, 240)
            cup_width = 48 if small else 96
            for index, (amount, capacity) in enumerate(zip(state, capacities)):
                cx = width / 2 + (index * 2 - 1) * (48 if small else 96)
                bottom = (height + cup_height) / 2 - 12
                top = bottom - cup_height * capacity / max(capacities)
                canvas.create_rectangle(cx - cup_width / 2, top, cx + cup_width / 2, bottom,
                                        fill=BG, outline=MUTED, width=2)
                if amount:
                    water_top = bottom - cup_height * amount / max(capacities)
                    canvas.create_rectangle(cx - cup_width / 2 + 2, water_top, cx + cup_width / 2 - 2,
                                            bottom - 2, fill="#D4D4D4", outline="")
                canvas.create_text(cx, bottom + 16, text=f"{'AB'[index]}   {amount} / {capacity} L",
                                   fill=MUTED, font=(FONT, -12 if small else -16))
                if not small:
                    canvas.create_text(cx, top - 24, text=f"{capacity} 升杯", fill=TEXT, font=(FONT, -18))
        else:
            canvas.create_rectangle(width * .38, 8, width * .62, height - 8, fill=BG, outline="")
            for offset in (-16, 0, 16):
                canvas.create_line(width / 2 + offset, 24, width / 2 + offset, height - 24, fill=LINE)
            if not small:
                for bank, title in enumerate(("左岸", "右岸")):
                    canvas.create_text(width * (.18 if bank == 0 else .82), 24, text=title,
                                       fill=MUTED, font=(FONT, -14))
            positions = [0, 0]
            for name, bank in zip(("农夫", "狼", "羊", "菜"), state):
                cx = width * (.18 if bank == 0 else .82)
                cy = height * (positions[bank] + .5) / 4 if small else 80 + positions[bank] * 64
                positions[bank] += 1
                if not small:
                    canvas.create_rectangle(cx - 48, cy - 20, cx + 48, cy + 20, fill=RAISED, outline="")
                canvas.create_text(cx, cy, text=name, fill=TEXT, font=(FONT, -12 if small else -18))
            canvas.create_text(width / 2, height / 2, text="河", fill=MUTED, font=(FONT, -14 if small else -24))


if __name__ == "__main__":
    root = tk.Tk()
    app = LabApp(root)
    root.mainloop()
