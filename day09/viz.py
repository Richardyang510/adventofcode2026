from pathlib import Path
import importlib.util
import tkinter as tk


def load_sol_module():
    sol_path = Path(__file__).resolve().parent / "day09.py"
    spec = importlib.util.spec_from_file_location("day09", sol_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class PipeGridVisualizer:
    def __init__(self, root, sol_mod):
        self.root = root
        self.sol = sol_mod
        self.root.title(f"Pipe Loop Solver Visualizer — input{self.sol.INPUT}.txt")

        # Load fresh base grid and run initial constraint propagation
        base_grid = [row[:] for row in self.sol.g]
        self.initial_grid = [row[:] for row in base_grid]
        self.grid = [row[:] for row in base_grid]

        self.rows = len(self.grid)
        self.cols = len(self.grid[0])

        # Compute cell size so large grids (e.g. 140x140) still fit comfortably
        max_dim = max(self.rows, self.cols)
        self.cell_size = max(6, min(48, 840 // max_dim))
        self.pad = 16

        self.running = False
        self.solved = False
        self.steps = 0
        self.after_id = None
        self.stack = None
        self.root_changed = []

        self._build_ui()
        self._init_search_state()
        self.draw_grid()

    def _build_ui(self):
        controls = tk.Frame(self.root, padx=8, pady=6)
        controls.pack(fill=tk.X)

        self.play_btn = tk.Button(controls, text="Play", width=8, command=self.toggle_play)
        self.play_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.step_btn = tk.Button(controls, text="Step", width=8, command=self.step_once)
        self.step_btn.pack(side=tk.LEFT, padx=(0, 6))

        self.reset_btn = tk.Button(controls, text="Reset", width=8, command=self.reset)
        self.reset_btn.pack(side=tk.LEFT, padx=(0, 12))

        tk.Label(controls, text="Delay (ms):").pack(side=tk.LEFT)
        self.delay_var = tk.IntVar(value=15)
        delay_scale = tk.Scale(
            controls,
            from_=1,
            to=250,
            orient=tk.HORIZONTAL,
            variable=self.delay_var,
            length=120,
        )
        delay_scale.pack(side=tk.LEFT, padx=(4, 12))

        tk.Label(controls, text="Steps/tick:").pack(side=tk.LEFT)
        self.batch_var = tk.IntVar(value=1 if max(self.rows, self.cols) <= 20 else 25)
        batch_scale = tk.Scale(
            controls,
            from_=1,
            to=200,
            orient=tk.HORIZONTAL,
            variable=self.batch_var,
            length=120,
        )
        batch_scale.pack(side=tk.LEFT, padx=(4, 12))

        canvas_w = self.cols * self.cell_size + self.pad * 2
        canvas_h = self.rows * self.cell_size + self.pad * 2
        self.canvas = tk.Canvas(self.root, width=canvas_w, height=canvas_h, bg="#181a1f")
        self.canvas.pack(padx=8, pady=(0, 6))

        status_bar = tk.Frame(self.root, padx=8, pady=4, height=24)
        status_bar.pack(fill=tk.X, pady=(0, 8))
        status_bar.pack_propagate(False)

        self.status_var = tk.StringVar(value="Ready")
        status_label = tk.Label(
            status_bar,
            textvariable=self.status_var,
            font=("TkDefaultFont", 10, "bold"),
            anchor="w",
            justify=tk.LEFT,
        )
        status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def _pick_mrv(self):
        best_cell = None
        best_cands = None
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == ".":
                    cands = self.sol.possible_traces(self.grid, r, c)
                    if len(cands) == 1:
                        return (r, c), cands
                    if best_cands is None or len(cands) < len(best_cands):
                        best_cell = (r, c)
                        best_cands = cands
        if best_cell is None:
            return None
        return best_cell, best_cands

    def _propagate_and_pick(self):
        changed = []
        while True:
            progressed = False
            best_cell = None
            best_cands = None

            for r in range(self.rows):
                for c in range(self.cols):
                    if self.grid[r][c] == ".":
                        cands = self.sol.possible_traces(self.grid, r, c)
                        if len(cands) == 0:
                            return "dead", None, None, changed
                        if len(cands) == 1:
                            self.grid[r][c] = cands[0]
                            changed.append((r, c))
                            progressed = True
                            break
                        if best_cands is None or len(cands) < len(best_cands):
                            best_cell = (r, c)
                            best_cands = cands
                if progressed:
                    break

            if not progressed:
                if best_cell is None:
                    return "full", None, None, changed
                return "ok", best_cell, best_cands, changed

    def _undo(self, changed):
        for r, c in changed:
            self.grid[r][c] = "."

    def _init_search_state(self):
        self.steps = 0
        self.solved = False
        self.stack = None
        self.root_changed = []

        status, cell, cands, prop_changed = self._propagate_and_pick()
        self.root_changed.extend(prop_changed)

        if status == "full":
            if self.sol.is_solution(self.grid):
                self.solved = True
                self.status_var.set(f"Solved! Cost: {self.sol.print_cost(self.grid)}")
            else:
                self.status_var.set("Full grid reached — no valid loop")
            return

        if status == "dead":
            self.status_var.set("Dead end on initial propagation")
            return

        r, c = cell
        self.stack = [[r, c, cands, 0, []]]
        self.status_var.set(f"Searching... ({self.rows}x{self.cols})")

    def _advance_step(self):
        if self.solved or self.stack is None:
            return False

        self.steps += 1
        frame = self.stack[-1]
        fr, fc, fcands, idx, frame_changed = frame

        if idx >= len(fcands):
            self._undo(frame_changed)
            self.stack.pop()
            if not self.stack:
                self._undo(self.root_changed)
                self.stack = None
                self.status_var.set(f"No solution found after {self.steps} steps")
                return False
            return True

        cand = fcands[idx]
        frame[3] += 1

        self._undo(frame_changed)
        frame_changed.clear()

        self.grid[fr][fc] = cand
        frame_changed.append((fr, fc))

        st, nxt_cell, nxt_cands, prop_changed = self._propagate_and_pick()
        frame_changed.extend(prop_changed)

        if st == "dead":
            self.status_var.set(f"Step {self.steps}: dead end at ({fr}, {fc}) with {cand}")
            return True

        if st == "full":
            if self.sol.is_solution(self.grid):
                self.solved = True
                self.stack = None
                self.status_var.set(
                    f"Solved in {self.steps} steps! Cost: {self.sol.print_cost(self.grid)}"
                )
                return False
            self.status_var.set(f"Step {self.steps}: full grid invalid loop")
            return True

        nr, nc = nxt_cell
        self.stack.append([nr, nc, nxt_cands, 0, []])
        self.status_var.set(f"Step {self.steps}: trying {cand} at ({fr}, {fc}) -> next ({nr}, {nc})")
        return True

    def step_once(self):
        self._advance_step()
        self.draw_grid()

    def toggle_play(self):
        if self.solved or self.stack is None:
            return
        self.running = not self.running
        self.play_btn.config(text="Pause" if self.running else "Play")
        if self.running:
            self._schedule_tick()
        elif self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _schedule_tick(self):
        if not self.running:
            return
        batch = max(1, self.batch_var.get())
        keep_going = True
        for _ in range(batch):
            keep_going = self._advance_step()
            if not keep_going:
                break

        self.draw_grid()

        if not keep_going:
            self.running = False
            self.play_btn.config(text="Play")
            return

        self.after_id = self.root.after(max(1, self.delay_var.get()), self._schedule_tick)

    def reset(self):
        self.running = False
        self.play_btn.config(text="Play")
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.grid = [row[:] for row in self.initial_grid]
        self._init_search_state()
        self.draw_grid()

    def draw_grid(self):
        self.canvas.delete("all")
        cs = self.cell_size
        half = cs / 2
        pipe_w = max(1.5, cs * 0.22)

        active_cell = None
        if self.stack:
            active_cell = (self.stack[-1][0], self.stack[-1][1])

        for r in range(self.rows):
            for c in range(self.cols):
                x0 = self.pad + c * cs
                y0 = self.pad + r * cs
                x1 = x0 + cs
                y1 = y0 + cs
                cx = x0 + half
                cy = y0 + half

                tile = self.grid[r][c]

                if tile == "#":
                    self.canvas.create_rectangle(x0, y0, x1, y1, fill="#3a3f4b", outline="#23262e")
                    continue

                bg = "#252932" if tile == "." else "#1e293b"
                if active_cell == (r, c):
                    bg = "#3b2f13"
                elif self.solved:
                    bg = "#132e24"

                self.canvas.create_rectangle(x0, y0, x1, y1, fill=bg, outline="#2e3440")

                if tile == ".":
                    if cs >= 12:
                        dot_r = max(1.5, cs * 0.08)
                        self.canvas.create_oval(
                            cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r,
                            fill="#64748b", outline=""
                        )
                    continue

                color = "#38bdf8" if not self.solved else "#34d399"
                if active_cell == (r, c):
                    color = "#fbbf24"

                ends = self.sol.PIPES.get(tile, ())
                for d in ends:
                    if d == "U":
                        self.canvas.create_line(cx, cy, cx, y0, fill=color, width=pipe_w, capstyle=tk.ROUND)
                    elif d == "D":
                        self.canvas.create_line(cx, cy, cx, y1, fill=color, width=pipe_w, capstyle=tk.ROUND)
                    elif d == "L":
                        self.canvas.create_line(cx, cy, x0, cy, fill=color, width=pipe_w, capstyle=tk.ROUND)
                    elif d == "R":
                        self.canvas.create_line(cx, cy, x1, cy, fill=color, width=pipe_w, capstyle=tk.ROUND)


def main():
    sol_mod = load_sol_module()
    root = tk.Tk()
    PipeGridVisualizer(root, sol_mod)
    root.mainloop()


if __name__ == "__main__":
    main()