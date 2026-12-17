# Wordle Solver

A desktop Wordle solver built with Python and `tkinter`. It features an interactive 6-row Wordle board that filters valid 5-letter English words in real time as you enter your guesses and click tiles to match your game's colors.

## Features
- **Interactive 6×5 Wordle Board:** Type directly onto the grid or click a suggested word to fill the active row.
- **Live Color Toggling:** Click any tile to cycle through **Gray → Yellow → Green** and immediately update the remaining possibilities.
- **Smart Duplicate Handling:** Accurately evaluates duplicate letters using Wordle's exact two-pass coloring rules.
- **Frequency-Based Suggestions:** Ranks remaining words by prioritizing common, unique letters to narrow down answers quickly.

## Requirements
- **Python 3.x**
- **tkinter** (included by default with Python on Windows and macOS)

### Linux Users (Ubuntu / Debian)
If `tkinter` is not already installed on your system, install it with:
```bash
sudo apt update
sudo apt install python3-tk
```

## Installation & Usage
1. **Clone the repository:**
   ```bash
   git clone https://github.com/vartsa/wordle-solver.git
   cd wordle-solver
   ```

2. **Run the solver:**
   ```bash
   python3 solver.py
   ```
   *(Make sure `words.txt` is in the same directory as `solver.py`.)*

3. **How to use:**
   - Type a 5-letter word on your keyboard (or click a word from the **Suggestions** panel on the right).
   - Click each letter tile on the board to match the colors from your Wordle game (**Gray**, **Yellow**, or **Green**).
   - Pick the next top suggestion and repeat until solved.
  
   - ## Credits
- Word list (`words.txt`) sourced from https://gist.github.com/dracos/dd0668f281e685bad51479e5acaadb93

## Credits
- Word list (`words.txt`) sourced from [dracos/valid-wordle-words.txt](https://github.com).

<img width="617" height="511" alt="image" src="https://github.com/user-attachments/assets/60b4cf71-fb47-4669-8963-018d97a12d9b" />


