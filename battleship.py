import tkinter as tk
from tkinter import messagebox, simpledialog, Toplevel
import copy

BOARD_SIZE = 10
SHIPS = [4, 3, 3, 2, 2, 2, 1, 1, 1, 1]

# --- colors ---
COLOR_EMPTY = "#e6e6e6"
COLOR_MISS = "#5fa9ff"
COLOR_HIT = "#ff5a5a"
COLOR_SUNK = "#ffa500"     # orange
COLOR_SUGGEST = "#77dd77"  # green

class BattleshipAssistant:
    def __init__(self, root):
        self.root = root
        self.root.title("Battleship Assistant")

        # state
        self.board = [['.' for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.remaining_ships = SHIPS.copy()
        self.hits_unresolved = set()   # hits for ships not yet marked sunk
        self.hits_resolved = set()     # hits from ships that are already sunk

        # history for undo (push a full snapshot before every change)
        self.history = []

        # ui
        self.buttons = []
        self.suggest_cell = None

        self._build_ui()
        self._update_all()

    # ---------- UI ----------
    def _build_ui(self):
        self.root.configure(padx=8, pady=8)

        grid_frame = tk.Frame(self.root)
        grid_frame.grid(row=0, column=0, sticky="nw")

        for r in range(BOARD_SIZE):
            row_btns = []
            for c in range(BOARD_SIZE):
                btn = tk.Button(
                    grid_frame, text=" ", width=3, height=1,
                    relief="raised", bd=1, bg=COLOR_EMPTY,
                    command=lambda r=r, c=c: self._on_cell(r, c)
                )
                btn.grid(row=r, column=c, padx=1, pady=1)
                row_btns.append(btn)
            self.buttons.append(row_btns)

        side = tk.Frame(self.root)
        side.grid(row=0, column=1, sticky="n", padx=12)

        tk.Label(side, text="Remaining Ships", font=("Arial", 13, "bold")).pack(anchor="w")
        self.lbl_remaining = tk.Label(side, text="", font=("Arial", 12))
        self.lbl_remaining.pack(anchor="w", pady=(0, 10))

        tk.Label(side, text="Suggested Move", font=("Arial", 13, "bold")).pack(anchor="w")
        self.lbl_suggest = tk.Label(side, text="(waiting)", font=("Arial", 12), fg="green")
        self.lbl_suggest.pack(anchor="w", pady=(0, 10))

        bar = tk.Frame(side)
        bar.pack(anchor="w", pady=6)
        tk.Button(bar, text="Reset", command=self._reset).pack(side="left", padx=(0,6))
        self.btn_undo = tk.Button(bar, text="Undo (last)", command=self._undo, state="disabled")
        self.btn_undo.pack(side="left")

        # legend
        legend = tk.Frame(side)
        legend.pack(anchor="w", pady=12)
        tk.Label(legend, text="Legend", font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        items = [("Empty", COLOR_EMPTY), ("Miss", COLOR_MISS), ("Hit", COLOR_HIT),
                 ("Sunk", COLOR_SUNK), ("Best", COLOR_SUGGEST)]
        for i, (name, col) in enumerate(items, start=1):
            swatch = tk.Label(legend, width=2, bg=col)
            swatch.grid(row=i, column=0, padx=(0,6))
            tk.Label(legend, text=name).grid(row=i, column=1, sticky="w")

    def _on_cell(self, r, c):
        # Always allow editing (reselect). Open the action popup with current state.
        # Update suggestions immediately to avoid glitch
        self._update_all()
        self._popup_action(r, c)

    def _popup_action(self, r, c):
        win = Toplevel(self.root)
        win.title(f"Mark ({r}, {c})")
        win.resizable(False, False)

        cur = self.board[r][c]
        cur_text = "Empty"
        if cur == 'O':
            cur_text = "Miss"
        elif cur == 'X' and (r, c) in self.hits_resolved:
            cur_text = "Sunk/Resolved"
        elif cur == 'X':
            cur_text = "Hit"

        tk.Label(win, text=f"Cell ({r}, {c}) — Current: {cur_text}").pack(padx=10, pady=(10,6))

        btns = tk.Frame(win)
        btns.pack(padx=10, pady=(0,10))

        def save_snapshot():
            self.history.append((
                copy.deepcopy(self.board),
                self.remaining_ships.copy(),
                self.hits_unresolved.copy(),
                self.hits_resolved.copy(),
                self.suggest_cell
            ))
            self.btn_undo.config(state="normal")

        def do_miss():
            save_snapshot()
            self._set_cell_miss(r, c)
            win.destroy()
            self._update_all()

        def do_hit():
            save_snapshot()
            self._set_cell_hit(r, c)
            win.destroy()
            self._update_all()

        def do_sunk():
            save_snapshot()
            self._set_cell_sunk(r, c)
            win.destroy()
            self._update_all()

        def do_clear():
            save_snapshot()
            self._clear_cell_with_unsink_if_needed(r, c)
            win.destroy()
            self._update_all()

        tk.Button(btns, text="Miss", width=8, command=do_miss).grid(row=0, column=0, padx=4)
        tk.Button(btns, text="Hit", width=8, command=do_hit).grid(row=0, column=1, padx=4)
        tk.Button(btns, text="Sunk", width=8, command=do_sunk).grid(row=0, column=2, padx=4)
        tk.Button(btns, text="Clear", width=8, command=do_clear).grid(row=0, column=3, padx=4)

        win.transient(self.root)
        win.grab_set()
        self.root.wait_window(win)

    # ---------- cell setters ----------
    def _set_cell_miss(self, r, c):
        # Make empty first
        self._clear_cell_basic(r, c)
        self.board[r][c] = 'O'

    def _set_cell_hit(self, r, c):
        # If was resolved, we are turning it back to active hit (unsinking handled by Clear; here just set Hit)
        if (r, c) in self.hits_resolved:
            self.hits_resolved.remove((r, c))
        self.board[r][c] = 'X'
        self.hits_unresolved.add((r, c))

    def _set_cell_sunk(self, r, c):
        # Mark this as hit first
        self.board[r][c] = 'X'
        self.hits_unresolved.add((r, c))
        # ask sunk size
        size = simpledialog.askinteger("Sunk ship", "Enter sunk ship length:", minvalue=1, maxvalue=5, parent=self.root)
        if size is None:
            return
        if size in self.remaining_ships:
            self.remaining_ships.remove(size)
        else:
            messagebox.showwarning("Notice", f"Length {size} not in remaining list; removing the closest match.")
            if self.remaining_ships:
                self.remaining_ships.pop(0)

        # mark a contiguous line cluster through (r,c) as resolved
        cluster = self._extract_linear_cluster_through(r, c)
        if len(cluster) != size:
            cluster = self._trim_or_extend_to_size(cluster, size)

        for cell in cluster:
            self.hits_unresolved.discard(cell)
            self.hits_resolved.add(cell)
        
        # Auto-mark adjacent cells as misses (realistic Battleship rule)
        self._mark_adjacent_as_misses(cluster)

    def _clear_cell_with_unsink_if_needed(self, r, c):
        """Clear this cell. If it belongs to a resolved (orange) ship,
        'unsink' that ship: add its size back and make the remaining cells active hits."""
        if (r, c) in self.hits_resolved:
            # find the resolved line cluster going through this cell
            cluster = self._extract_linear_cluster_from_set(r, c, self.hits_resolved)
            L = len(cluster)
            # add back ship length
            self.remaining_ships.append(L)
            # convert the rest (except cleared cell) into unresolved hits (red)
            for rr, cc in cluster:
                if (rr, cc) != (r, c):
                    self.hits_resolved.discard((rr, cc))
                    self.hits_unresolved.add((rr, cc))
            # Clear adjacent misses that were auto-generated when ship was sunk
            self._clear_adjacent_misses(cluster)
        # Clear the cell fully
        self._clear_cell_basic(r, c)

    def _clear_cell_basic(self, r, c):
        # Remove any status from the cell
        if self.board[r][c] == 'X':
            self.hits_unresolved.discard((r, c))
            self.hits_resolved.discard((r, c))
        self.board[r][c] = '.'

    # ---------- logic ----------
    def _undo(self):
        if not self.history:
            return
        (self.board,
         self.remaining_ships,
         self.hits_unresolved,
         self.hits_resolved,
         self.suggest_cell) = self.history.pop()
        if not self.history:
            self.btn_undo.config(state="disabled")
        self._update_all()

    def _update_all(self):
        self.lbl_remaining.config(text=str(sorted(self.remaining_ships)))
        self._redraw_cells_basic()
        best_cells, score = self._suggest_best()
        self._highlight_suggestion(best_cells, score)

    def _reset(self):
        self.board = [['.' for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.remaining_ships = SHIPS.copy()
        self.hits_unresolved.clear()
        self.hits_resolved.clear()
        self.suggest_cell = None
        self.history.clear()
        self.btn_undo.config(state="disabled")
        self._update_all()

    def _redraw_cells_basic(self):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                t = self.board[r][c]
                if t == '.':
                    self.buttons[r][c].config(bg=COLOR_EMPTY, text=" ", relief="raised", bd=1)
                elif t == 'O':
                    self.buttons[r][c].config(bg=COLOR_MISS, text=" ", relief="raised", bd=1)
                elif t == 'X':
                    if (r, c) in self.hits_resolved:
                        self.buttons[r][c].config(bg=COLOR_SUNK, text=" ", relief="raised", bd=1)
                    else:
                        self.buttons[r][c].config(bg=COLOR_HIT, text=" ", relief="raised", bd=1)

    def _highlight_suggestion(self, cells, score):
        # clear old suggestion paint first - clear all cells that might have been highlighted
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == '.':
                    self.buttons[r][c].config(bg=COLOR_EMPTY, text=" ", relief="raised", bd=1)

        self.suggest_cell = cells[0] if cells else None  # keep first for backward compatibility
        if not cells:
            self.lbl_suggest.config(text="No moves")
            return
        
        # Update label to show count and score
        if len(cells) == 1:
            r, c = cells[0]
            self.lbl_suggest.config(text=f"({r}, {c})  Score: {score}")
        else:
            self.lbl_suggest.config(text=f"{len(cells)} cells  Score: {score}")
        
        # Highlight all best cells
        for r, c in cells:
            if self.board[r][c] == '.':
                self.buttons[r][c].config(bg=COLOR_SUGGEST, text="★", relief="raised", bd=2)

    # ----- probability + hunt weighting -----
    def _suggest_best(self):
        prob = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

        # 1) Base probability: count all valid placements for each remaining ship
        for L in self.remaining_ships:
            # horizontal segments
            for r in range(BOARD_SIZE):
                for c in range(BOARD_SIZE - L + 1):
                    seg = [(r, c + k) for k in range(L)]
                    if self._placement_valid(seg):
                        for (rr, cc) in seg:
                            if self.board[rr][cc] == '.':
                                prob[rr][cc] += 1
            # vertical segments
            for r in range(BOARD_SIZE - L + 1):
                for c in range(BOARD_SIZE):
                    seg = [(r + k, c) for k in range(L)]
                    if self._placement_valid(seg):
                        for (rr, cc) in seg:
                            if self.board[rr][cc] == '.':
                                prob[rr][cc] += 1

        # 2) Hunt mode boost for unresolved hit clusters
        clusters = self._hit_clusters()
        if clusters:
            for cluster in clusters:
                boost_cells = self._cluster_frontier_cells(cluster)
                for (rr, cc) in boost_cells:
                    if self.board[rr][cc] == '.':
                        prob[rr][cc] += 200  # big boost to dominate during hunt

        # find all cells with the highest probability
        best_cells = []
        best_score = -1
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == '.':
                    if prob[r][c] > best_score:
                        best_score = prob[r][c]
                        best_cells = [(r, c)]
                    elif prob[r][c] == best_score:
                        best_cells.append((r, c))

        # fallback: first empty if no score
        if not best_cells:
            for r in range(BOARD_SIZE):
                for c in range(BOARD_SIZE):
                    if self.board[r][c] == '.':
                        return [(r, c)], 0
            return [], 0

        return best_cells, best_score

    def _mark_adjacent_as_misses(self, ship_cells):
        """Mark all cells adjacent to a sunk ship as misses (realistic Battleship rule)."""
        adjacent_cells = set()
        
        # Find all adjacent cells (including diagonals)
        for r, c in ship_cells:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and 
                        self.board[nr][nc] == '.' and (nr, nc) not in ship_cells):
                        adjacent_cells.add((nr, nc))
        
        # Mark all adjacent cells as misses
        for r, c in adjacent_cells:
            self.board[r][c] = 'O'

    def _clear_adjacent_misses(self, ship_cells):
        """Clear misses that were auto-generated around a ship when it was sunk."""
        adjacent_cells = set()
        
        # Find all adjacent cells (including diagonals)
        for r, c in ship_cells:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and 
                        self.board[nr][nc] == 'O' and (nr, nc) not in ship_cells):
                        adjacent_cells.add((nr, nc))
        
        # Clear all adjacent misses (but only if they're not adjacent to other resolved ships)
        for r, c in adjacent_cells:
            # Check if this miss is adjacent to any other resolved ship
            should_clear = True
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and 
                        (nr, nc) in self.hits_resolved and (nr, nc) not in ship_cells):
                        should_clear = False
                        break
                if not should_clear:
                    break
            
            if should_clear:
                self.board[r][c] = '.'

    def _placement_valid(self, seg):
        # cannot overlap with misses
        for (r, c) in seg:
            if self.board[r][c] == 'O':
                return False
        # allow hits (both unresolved and resolved) to be inside segments
        return True

    # ----- hunt helpers -----
    def _hit_clusters(self):
        """Group unresolved hits into 4-neighbor clusters (orthogonal)."""
        hits = set(self.hits_unresolved)
        clusters = []
        while hits:
            start = hits.pop()
            cluster = {start}
            stack = [start]
            while stack:
                r, c = stack.pop()
                for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
                    nr, nc = r+dr, c+dc
                    if (nr, nc) in hits:
                        hits.remove((nr, nc))
                        cluster.add((nr, nc))
                        stack.append((nr, nc))
            clusters.append(sorted(cluster))
        return clusters

    def _cluster_frontier_cells(self, cluster):
        """Cells to try next for a cluster:
           - size 1: four neighbors
           - size >=2 and aligned: extend the ends along the line
           - L-shape: neighbors of all cells (orthogonal only)
        """
        cluster = sorted(cluster)
        cells = set()

        if len(cluster) == 1:
            (r, c) = cluster[0]
            for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == '.':
                    cells.add((nr, nc))
            return cells

        same_row = all(r == cluster[0][0] for r, _ in cluster)
        same_col = all(c == cluster[0][1] for _, c in cluster)

        if same_row:
            r = cluster[0][0]
            cols = sorted(c for _, c in cluster)
            for cand in [(r, min(cols)-1), (r, max(cols)+1)]:
                rr, cc = cand
                if 0 <= rr < BOARD_SIZE and 0 <= cc < BOARD_SIZE and self.board[rr][cc] == '.':
                    cells.add(cand)
            return cells

        if same_col:
            c = cluster[0][1]
            rows = sorted(r for r, _ in cluster)
            for cand in [(min(rows)-1, c), (max(rows)+1, c)]:
                rr, cc = cand
                if 0 <= rr < BOARD_SIZE and 0 <= cc < BOARD_SIZE and self.board[rr][cc] == '.':
                    cells.add(cand)
            return cells

        # L-shape / ambiguous: include the 4-neighbors of all cluster cells
        for (r, c) in cluster:
            for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
                nr, nc = r+dr, c+dc
                if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == '.':
                    cells.add((nr, nc))
        return cells

    def _extract_linear_cluster_through(self, r, c):
        """Return the maximal straight (row or column) run of 'X' through (r,c)."""
        # check row
        row_cells = []
        cc = c
        while cc >= 0 and self.board[r][cc] == 'X':
            cc -= 1
        cc += 1
        while cc < BOARD_SIZE and self.board[r][cc] == 'X':
            row_cells.append((r, cc))
            cc += 1

        # check col
        col_cells = []
        rr = r
        while rr >= 0 and self.board[rr][c] == 'X':
            rr -= 1
        rr += 1
        while rr < BOARD_SIZE and self.board[rr][c] == 'X':
            col_cells.append((rr, c))
            rr += 1

        # choose longer as the intended ship direction (ties prefer row)
        return row_cells if len(row_cells) >= len(col_cells) else col_cells

    def _extract_linear_cluster_from_set(self, r, c, source_set):
        """Like above, but restricted to cells inside a given set (used for unsinking)."""
        # horizontal
        row_cells = []
        cc = c
        while cc >= 0 and (r, cc) in source_set:
            cc -= 1
        cc += 1
        while cc < BOARD_SIZE and (r, cc) in source_set:
            row_cells.append((r, cc))
            cc += 1
        # vertical
        col_cells = []
        rr = r
        while rr >= 0 and (rr, c) in source_set:
            rr -= 1
        rr += 1
        while rr < BOARD_SIZE and (rr, c) in source_set:
            col_cells.append((rr, c))
            rr += 1
        return row_cells if len(row_cells) >= len(col_cells) else col_cells

    def _trim_or_extend_to_size(self, line_cells, size):
        """Given a straight line of Xs, return a contiguous segment (including some/all of them)
        of the requested size."""
        if not line_cells:
            return []
        # Build continuous coordinates along the line
        if len({r for r, _ in line_cells}) == 1:
            # horizontal
            r = line_cells[0][0]
            cols = sorted(c for _, c in line_cells)
            while len(cols) > size:
                cols.pop(0)
            return [(r, c) for c in cols][:size]
        else:
            # vertical
            c = line_cells[0][1]
            rows = sorted(r for r, _ in line_cells)
            while len(rows) > size:
                rows.pop(0)
            return [(r, c) for r in rows][:size]


if __name__ == "__main__":
    root = tk.Tk()
    app = BattleshipAssistant(root)
    root.mainloop()
