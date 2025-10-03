## Battleship Assistant (Python/Tkinter)

An interactive Battleship helper app built with Python and Tkinter. It maintains a 10×10 board, tracks your moves (hits, misses, sunk ships), and suggests the best next shot using a probability-driven algorithm with hunt-mode weighting. Designed for real games: when you mark a ship as sunk, the app automatically marks all surrounding cells as misses.

### Features

- Suggests optimal shots based on remaining ship sizes and valid placements
- Hunt mode boosts cells adjacent to unresolved hit clusters
- Highlights all cells tied for highest probability (not just one)
- Separate coloring for empty, miss, hit, and sunk/resolved cells
- Auto-mark surrounding cells as misses when a ship is sunk (realistic rule)
- Undo (full-state snapshot) and Reset
- Clear, Hit, Miss, and Sunk actions via a simple popup menu

### Screens and Colors

- Empty: light gray
- Miss: blue
- Hit (unresolved): red
- Sunk/Resolved hits: orange
- Suggested best cells: green with a star (★)

### How the suggestions work

1. For each remaining ship length, the app counts all valid horizontal/vertical placements that do not overlap a known miss.
2. Each empty cell gets +1 for every valid placement that covers it.
3. Hunt mode: cells at the frontier of unresolved hit clusters get a large bonus to prioritize finishing ships.
4. All empty cells with the maximum score are highlighted as suggestions.

### Requirements

- Python 3.8+
- Tkinter (bundled with most standard Python installs on Windows/macOS/Linux)

### Getting Started

1. Clone or download this repository.
2. (Optional) Create and activate a virtual environment.
3. Install Python if you do not have it.

### Run

On Windows (PowerShell):

```powershell
python battleship.py
```

On macOS/Linux (Terminal):

```bash
python3 battleship.py
```

### Using the App

1. Click any cell to open the action popup:
   - Miss: mark as water
   - Hit: mark as hit (unresolved)
   - Sunk: mark as hit and enter the ship’s length; the contiguous line of hits is resolved and surrounding cells become misses automatically
   - Clear: remove any status; if clearing part of a resolved ship, it will be “unsunk” (length returned to remaining list and surrounding auto-misses are cleared when safe)
2. The right panel shows:
   - Remaining ship lengths
   - Suggested Move(s): all highest-scoring cells are highlighted in green with a star
3. Use Reset to start over; use Undo to revert the last change.

### Notes

- Suggestions auto-refresh when you interact with the board.
- If multiple cells share the top score, all are highlighted.
- The app is desktop-focused (Tkinter). For phones, consider a web or Flutter port.

### File Overview

- `battleship.py`: Main application (UI, state, probability logic)

### Roadmap Ideas

- Web version (so it runs on phones/tablets via browser)
- Native mobile version (Flutter)
- Persistent save/load of board state
- Theme customization and keyboard shortcuts
