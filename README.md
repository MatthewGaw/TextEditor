# TextEditor

A lightweight Python code editor built with `pygame-ce`. Features live syntax highlighting, an in-app command console for running/saving/opening code, and fully configurable colors and behavior.

## Features

- **Syntax highlighting** — strings, comments, numbers, operators, and keywords are colored live as you type (powered by Python's built-in `tokenize` module).
- **Run code in-place** — execute the contents of the editor in a sandboxed subprocess and view stdout/stderr in a dedicated, scrollable output screen.
- **Save & open files** — save your work or load an existing `.py` file without leaving the editor.
- **Command View** — press `Esc` to open a command console (`run`, `save`, `open`, `settings`, `help`) instead of hunting through menus.
- **In-app settings editor** — change colors, font size, window size, undo limit, and run timeout directly from the Command View — changes are written straight into `Constants.py`.
- **Built-in help panel** — type `help` in the Command View for a full list of commands and settings.
- **Full text editing toolkit** — copy, cut, paste, select all, and multi-level undo.
- **auto-indent** — new lines inherit the previous line's indentation and automatically indent further after a line ending in `:`.
- **Word-jump navigation** — hold `Option`/`Alt` with the arrow keys to jump word-by-word.
- **Selection support** — `Shift` + arrow keys to select text, with visual highlighting.
- **Line numbers & status bar** — always know where your cursor is (`Ln`, `Col`).
- **Smooth scrolling viewport** — the view follows your cursor both horizontally and vertically as you type or navigate.
- **Resizable window** — drag the edges (or use a tool like Rectangle) to resize; the UI scales with the window.

## Requirements

This project requires `pygame-ce` — **not** standard `pygame`, as the two packages conflict. Any existing `pygame` code will still run normally under `pygame-ce`, and it's still imported as `import pygame`.

### Install

```bash
pip install pygame-ce pyperclip
```

### Uninstall previous pygame (if installed)

```bash
pip uninstall pygame
```

## Windows / Linux Setup

By default, keyboard shortcuts use the macOS `⌘` (Cmd) key. If you're on Windows or Linux, open `KeyDetection.py` and change:

```python
cmd_held = mods & pygame.KMOD_META
```

to:

```python
cmd_held = mods & pygame.KMOD_CTRL
```

This is called out in a comment at the top of the file as well.

## Usage

Run the editor with:

```bash
python Main.py
```

### Editing

Editing works like most standard text editors:

| Action | macOS | Windows / Linux |
|---|---|---|
| Copy | `⌘ + C` | `Ctrl + C` |
| Paste | `⌘ + V` | `Ctrl + V` |
| Cut | `⌘ + X` | `Ctrl + X` |
| Select All | `⌘ + A` | `Ctrl + A` |
| Undo | `⌘ + Z` | `Ctrl + Z` |
| Select text | `Shift` + Arrow Key | `Shift` + Arrow Key |
| Jump by word | `Option` + Arrow Key | `Alt` + Arrow Key |
| Move by line | `Up` / `Down` Arrow | `Up` / `Down` Arrow |
| New line (auto-indent) | `Enter` | `Enter` |
| Indent | `Tab` | `Tab` |

The window is scalable — drag from any edge, or use a window-management tool like Rectangle.

## Command View

Press `Esc` at any time to open the **Command View**. Commands are typed in lowercase; settings names should be written in uppercase with underscores between words (matching their names in `Constants.py`).

Type `help` inside the Command View to see the full command and settings reference at any time.

### Commands

| Command | Description |
|---|---|
| `run` | Runs the code currently in the editor in a separate process and opens a scrollable output screen showing stdout/stderr. Has a configurable timeout (`RUN_TIMEOUT`). |
| `save` | Prompts for a file name, then a save path, and writes the current editor contents to disk. |
| `open` | Prompts for a file name, then a path, and loads that file's contents into the editor. |
| `settings` | Switches to the settings editor — prompts for a setting name, then its new value, and writes the change directly into `Constants.py`. |
| `help` | Displays the contents of `Help.txt` in a scrollable panel. |

### Running Code

Type `run` in the Command View. This opens a new screen displaying the program's output (stdout and stderr combined). Use `Up`/`Down` to scroll, and `Esc` or `Enter` to close and return to editing.

### Saving & Opening Files

Type `save` or `open`, then enter the file name followed by the destination/source path. Paths are resolved starting at the **parent directory** of the project.

![Example save location](ExampleSaveLocation.png)

For example, you could save anywhere inside the surrounding Python folder.

### Changing Settings

Type `settings`, then the name of the setting you'd like to change, followed by its new value. Available settings (see `Constants.py`):

- `MAIN_BACKGROUND`
- `MAIN_FONT_WHITE`
- `MAIN_FONT_SIZE`
- `SCREEN_SIZE`
- `CMD_GREY`
- `SELECTION_COLOR`
- `UNDO_LIMIT`
- `RUN_TIMEOUT`

**Text/token colors** (the `tokenize.` prefix can be dropped when entering the setting name):

- `STRING`
- `COMMENT`
- `NUMBER`
- `OP`
- `KEYWORD_COLOR`

Changes are saved directly to `Constants.py` and take effect the next time the editor is launched.

## Project Structure

| File | Purpose |
|---|---|
| `Main.py` | Application entry point — sets up the window, event loop, and ties everything together. |
| `Letters.py` | Renders text, the cursor, selections, syntax-highlighted tokens, line numbers, and the status bar. |
| `KeyDetection.py` | Handles all keyboard input: typing, shortcuts, navigation, selection, and undo. |
| `ComandVeiw.py` | The Command View overlay — `run`, `save`, `open`, `settings`, and `help` flows. |
| `OutputVeiw.py` | Displays the output of `run`, with scrolling support. |
| `Runner.py` | Executes editor code in a sandboxed subprocess and captures its output. |
| `TokeniseLogic.py` | Tokenizes editor text using Python's `tokenize` module to drive syntax highlighting. |
| `Constants.py` | All configurable values — colors, sizes, limits, and timeouts. |
| `Help.txt` | Plain-text reference shown by the `help` command. |
