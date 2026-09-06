# TextEditor

A lightweight Python code editor built with `pygame-ce`. Live syntax highlighting, tabbed editing, an in-app command console for running/saving/opening code, and fully configurable colors and behavior.

## Features

- **Tabbed editing** — work on multiple files at once; each tab keeps its own text, cursor, undo history, and scroll position.
- **Syntax highlighting** — strings, comments, numbers, operators, and keywords are colored live as you type.
- **Run code in-place** — execute the editor's contents in a sandboxed subprocess and view stdout/stderr in a scrollable output screen.
- **Save & open files** — save your work or load an existing `.py` file without leaving the editor.
- **Command View** — press `Esc` to open a command console (`run`, `save`, `open`, `settings`, `help`).
- **In-app settings editor** — change colors, font size, window size, undo limit, and run timeout — written straight into `Constants.py`.
- **Full text editing toolkit** — copy, cut, paste, select all, click-to-position, click-drag selection, and multi-level undo.
- **Auto-indent** — new lines inherit the previous line's indentation and indent further after a line ending in `:`.
- **Word-jump navigation** — `Option`/`Alt` + arrow keys to jump word-by-word.
- **Line numbers & status bar**, smooth scrolling, and a resizable, scaling UI.

## Requirements

This project requires `pygame-ce` — **not** standard `pygame`, as the two packages conflict. It's still imported as `import pygame`.

```bash
pip uninstall pygame   # if previously installed
pip install pygame-ce pyperclip
```

## Windows / Linux Setup

Shortcuts default to the macOS `⌘` (Cmd) key. On Windows/Linux, open `KeyDetection.py` and `Main.py` and change:

```python
cmd_held = mods & pygame.KMOD_META
```

to:

```python
cmd_held = mods & pygame.KMOD_CTRL
```

### Native save & open dialogs

The `save` and `open` commands open native Finder panels by shelling out to
`osascript` (`ComandVeiw.py`, `choose_save_path` and `choose_open_path`), which
only exists on macOS. On other platforms both return `None` and the editor
automatically falls back to the original type-a-path prompt — no changes are
required for it to work.

If you'd like native dialogs on Windows/Linux too, replace the bodies of
`choose_save_path`/`choose_open_path` in `ComandVeiw.py` with a cross-platform
file dialog, e.g. using `tkinter`:

```python
def choose_save_path(self, default_name):
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    path = filedialog.asksaveasfilename(
        initialfile=default_name,
        defaultextension=".py",
    )
    root.destroy()
    return path or None

def choose_open_path(self):
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    path = filedialog.askopenfilename(defaultextension=".py")
    root.destroy()
    return path or None
```

`tkinter` ships with most Python installs, so this needs no extra dependency.

## Usage

```bash
python Main.py
```

| Action | macOS | Windows / Linux |
|---|---|---|
| Copy / Paste / Cut | `⌘C` / `⌘V` / `⌘X` | `Ctrl+C` / `Ctrl+V` / `Ctrl+X` |
| Select all | `⌘A` | `Ctrl+A` |
| Undo | `⌘Z` | `Ctrl+Z` |
| Select text | `Shift` + Arrow | `Shift` + Arrow |
| Jump by word | `Option` + Arrow | `Alt` + Arrow |
| New line (auto-indent) | `Enter` | `Enter` |
| Indent | `Tab` | `Tab` |
| Click | Move cursor | Move cursor |
| Click + drag | Select text | Select text |
| New tab | `⌘T` | `Ctrl+T` |
| Close tab | `⌘E` | `Ctrl+E` |
| Jump to tab 1-9 | `⌘1` – `⌘9` | `Ctrl+1` – `Ctrl+9` |
| Save | `⌘S` | `Ctrl+S` |

Tabs can also be clicked to switch, closed via their `x`, and created via the `+` button in the tab bar.

The window is scalable — drag from any edge, or use a window-management tool like Rectangle.

## Command View

Press `Esc` to open the Command View. Commands are lowercase; setting names are uppercase with underscores (matching `Constants.py`). Type `help` inside it for the full reference.

| Command | Description |
|---|---|
| `run` | Runs the editor contents in a separate process; opens a scrollable output screen (stdout/stderr). Configurable via `RUN_TIMEOUT`. |
| `save` | The first time, prompts for a file name then (on macOS) opens a native Finder save panel to pick the location. After that, writes straight back to the same path/name with no prompt — same as `⌘S`. |
| `save as` | Always opens the save prompt/panel, even if the tab has already been saved, so you can pick a different name or location. |
| `open` | On macOS, opens a native Finder open panel right away and loads the chosen file into the current tab. Falls back to prompting for a file name and path if the panel is unavailable or cancelled. |
| `settings` | Prompts for a setting name and value, writes the change into `Constants.py`. |
| `help` | Displays `Help.txt` in a scrollable panel. |

Paths are resolved starting at the **parent directory** of the project — e.g. you could save anywhere inside the surrounding Python folder.

Available settings: `MAIN_BACKGROUND`, `MAIN_FONT_WHITE`, `MAIN_FONT_SIZE`, `SCREEN_SIZE`, `CMD_GREY`, `SELECTION_COLOR`, `UNDO_LIMIT`, `RUN_TIMEOUT`, plus token colors `STRING`, `COMMENT`, `NUMBER`, `OP`, `KEYWORD_COLOR` (the `tokenize.` prefix can be dropped). Changes take effect on next launch.

## Project Structure

| File | Purpose |
|---|---|
| `Main.py` | Application entry point — window, event loop, and tab management. |
| `Tabs.py` | Tab and tab-bar model — per-tab state, rendering, and click handling. |
| `Letters.py` | Renders text, cursor, selections, syntax-highlighted tokens, line numbers, and status bar. |
| `KeyDetection.py` | Handles keyboard/mouse input: typing, shortcuts, navigation, selection, undo. |
| `ComandVeiw.py` | Command View overlay — `run`, `save`, `open`, `settings`, `help` flows. |
| `OutputVeiw.py` | Displays `run` output, with scrolling support. |
| `Runner.py` | Executes editor code in a sandboxed subprocess and captures output. |
| `TokeniseLogic.py` | Tokenizes editor text via Python's `tokenize` module for syntax highlighting. |
| `Constants.py` | All configurable values — colors, sizes, limits, timeouts. |
| `Help.txt` | Plain-text reference shown by the `help` command. |
