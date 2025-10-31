# Series Renamer (GUI)

A tiny cross‑platform GUI tool to batch‑rename files with numbered series, like:

- **Integer series:** `1, 2, 3, …` (with optional zero‑padding: `001, 002, …`)
- **Decimal series:** `1.1, 1.2, 1.3, …` (step size inferred from the number of decimal places in your start value)

You can place the series as a **prefix** or **suffix**, choose a **separator** (space/hyphen/underscore), and decide whether to **keep the original name** alongside the series.

---

## Features
- Choose series type: **Integer** or **Decimal**
- Set **start value** (e.g., `1` or `1.1`)
- **Prefix/Suffix** placement + custom **separator**
- Option to **include original filename**
- Optional **zero‑padding** for integers (e.g., `001`)
- **Add/Remove/Clear** files and **reorder** (Move Up/Down)
- **Preview** before renaming
- Smart **conflict handling** (add counter or skip)
- **CSV log** of renames for reference/rollback

> ℹ️ Decimal mode automatically picks step size from your input. For example:
> - Start `1.1` → step `0.1` → `1.1, 1.2, 1.3, …`
> - Start `2.05` → step `0.01` → `2.05, 2.06, 2.07, …`

---

## How to run (no install)

> Requires Python 3.8+ (Tkinter is included with most Python distributions on Windows/macOS/Linux).

1. **Download** this repository (or the ZIP the assistant provided).
2. Double‑click `app.py` *(or)* run from a terminal:
   ```bash
   python app.py
   ```

---

## Build a Windows `.exe` (optional)

You can bundle the app into a single executable using **PyInstaller**:

```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --name "SeriesRenamer" app.py
```

Your EXE will be in the `dist/` folder: `dist/SeriesRenamer.exe`

**Tips**
- If your Python is 32‑bit/64‑bit, the EXE will match that.
- No extra requirements are needed (standard library only).

---

## Usage tips
- **Order matters**: Use *Move Up/Down* to set the exact order you want files renamed.
- **Zero padding**: Turn this on if you want fixed‑width integers (`001…100`). Width is chosen automatically based on the count.
- **Collisions**: If a target name already exists, choose *Add counter* to save as `name (1).ext`, `name (2).ext`, etc., or *Skip* to leave those files unchanged.
- A **CSV log** is saved next to the first renamed file (e.g., `rename_log_20250101_123000.csv`).

---

## Safety & rollback
- The app writes a CSV log of `old_path,new_path`. You can manually revert if needed.
- Always preview results and consider testing on sample files first.

---

## License
MIT License
