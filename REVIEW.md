# Code Review — TextEditor

A review of the project written as a learning document. Every item explains **what goes wrong**,
**why it happens**, **how to fix it**, and — most importantly — **the general idea to take away**,
because the idea is worth more than the fix.

Reviewed at commit `1950768`. Line numbers refer to the code as it was then.

---

## First: this is a real program

Before the list of problems, it's worth being clear about what has been built here, because a
review is a list of things that are wrong and can give a misleading impression.

This is a working text editor with syntax highlighting, undo, click-and-drag selection,
word-jumping, auto-indent, a command palette, file save/load, and the ability to run the code
you're editing. That is a genuinely substantial program. Several parts of it are done the way a
professional would do them:

- **`Letters.py:47-59` — scroll that follows the cursor.** The logic "if the cursor has gone above
  the top of the view, move the view up; if it's gone below the bottom, move the view down" is
  exactly right, and it handles both axes. Lots of people get this wrong.
- **`Main.py:59-61` — caching the tokenizer.** Re-tokenizing the whole document 60 times a second
  would be slow, so the result is cached and only recomputed when the text actually changes.
  Noticing that on your own is good instinct.
- **`ComandVeiw.py:7` — building a path from `__file__`.** This is the correct, portable way to
  find a file that lives next to your source code. (Finding #8 below is about the one place this
  pattern *wasn't* used — which means the right answer was already in the file.)
- **`Runner.py:39-43` — a `finally` block to delete the temp file.** `finally` runs whether or not
  something went wrong, so the temp file gets cleaned up even if the code crashed. That's careful.
- **`ComandVeiw.py:31,61-113` — a state machine.** The `state` variable ("COMMAND" →
  "GET_FILENAME" → "GET_PATH") is a real design pattern with a real name, and it's the right tool
  for a multi-step prompt.

So the findings below are not "you did this wrong." They're the next layer of things to learn,
and most of them are mistakes that experienced programmers make too.

---

## How to use this document

The findings are grouped by how much they matter, not by which file they're in.

| Group | What it means | Where |
|---|---|---|
| **Group 1 — Fix first** | Bugs that crash the app or lose your work | #1–#2 |
| **Group 2 — Wrong behaviour** | The editor does something other than what you'd expect | #3–#7 |
| **Group 3 — Speed** | It works, but does far more work than it needs to | #8–#10 |
| **Group 4 — Design** | The code works but is getting hard to change safely | #11–#14 |
| **Group 5 — Tidying** | Small things worth doing at some point | #15+ |

There's a suggested order at the bottom, plus a glossary of the terms used, and some exercises.

---

# Group 1 — Fix these first

These two can destroy work, so they're worth doing before anything else. Both are small fixes.

---

## 1. Closing the window during a command crashes the editor

**Where:** `ComandVeiw.py:40-41`, and the identical code at `OutputVeiw.py:26-27`

### What goes wrong

Press `Esc` to open the command bar, then click the window's red close button. Instead of closing,
the app crashes:

```
pygame.error: video system not initialized
```

Any unsaved text is gone.

### Why it happens

Here's the code:

```python
if event.type == pygame.QUIT:
    pygame.quit()
```

`pygame.quit()` doesn't stop your program. It shuts down pygame's internals — the window, the
graphics system, the event system — and then returns, and your program keeps running. It's a
*cleanup* function, not an *exit* function. That's an easy thing to misread from the name.

So the loop condition `while active:` is still `True`, and the very next thing that happens is
line 124:

```python
screen.fill(MAIN_BACKGROUND)
```

...which asks a graphics system that no longer exists to draw something. Crash.

### The fix

The command view's job is to run *its* loop. Deciding to close the whole program is not its job —
that belongs to `Main.py`, which owns the main loop. So the command view should just stop, and
hand the quit event back:

```python
if event.type == pygame.QUIT:
    active = False
    pygame.event.post(pygame.event.Event(pygame.QUIT))
```

`active = False` ends this loop cleanly. `pygame.event.post` puts the quit event *back* in the
queue, so when control returns to `Main.py`, its loop sees the quit event on the next frame, sets
`running = False`, exits normally, and reaches the single `pygame.quit()` at `Main.py:77`.

Make the same change in `OutputVeiw.py:26-27`.

### The idea to remember

**One owner per resource.** Something that gets created in one place should get destroyed in one
place. `pygame.quit()` should appear exactly once in the whole project — in `Main.py`, which is
also the only file that calls `pygame.display.init()`. When shutdown code is scattered across
three files, sooner or later two of them disagree about whether the system is still alive.

A good habit: whenever you write cleanup code, ask "who else might also be doing this?"

---

## 2. The `settings` command can permanently break the editor

**Where:** `ComandVeiw.py:230-256`

### What goes wrong

Type `settings`, then `MAIN_FONT_SIZE`, then — as a typo, or just experimenting — `big`.

Line 249 writes this into `Constants.py`:

```python
MAIN_FONT_SIZE = big
```

Now try to start the editor again:

```
NameError: name 'big' is not defined
```

The editor won't start. And the only way to change the setting back is the `settings` command,
which lives *inside* the editor that now refuses to start. You have to open `Constants.py` in a
different program to rescue it.

Entering `0` breaks it a second way: `font.get_sized_height()` returns `0`, and then every mouse
click hits `doc_y // line_height` at `KeyDetection.py:22` and dies with `ZeroDivisionError`.

### Why it happens

The value goes from the user's keyboard straight into a Python source file, with nothing in
between:

```python
try:
    value = valueinput
except (ValueError, SyntaxError):
    value = valueinput
```

Look closely at that `try` block. `value = valueinput` is just an assignment — it cannot raise
`ValueError`, it cannot raise `SyntaxError`, and both branches do exactly the same thing. This
code does nothing at all.

But it's *interesting* that it does nothing, because it tells us something: whoever wrote it
(you, or an AI helping) knew a check belonged here. `ValueError` and `SyntaxError` are exactly the
two exceptions that `ast.literal_eval` raises. The shape of the safety check is here; the check
itself never got written.

### The fix

`ast.literal_eval` takes a string and turns it into the Python value it represents — `"12"`
becomes the integer `12`, `"(1, 2, 3)"` becomes a tuple — and raises an error for anything that
isn't a plain literal. It's the safe version of `eval`: it will never run code, only read values.

```python
import ast

# Sensible ranges for the settings that can break the app if they're silly.
SETTING_RULES = {
    "MAIN_FONT_SIZE": (int, 6, 72),
    "UNDO_LIMIT":     (int, 1, 1000),
    "RUN_TIMEOUT":    (int, 1, 300),
}

def apply_setting_change(self, setting_name, valueinput):
    try:
        value = ast.literal_eval(valueinput)
    except (ValueError, SyntaxError):
        print(f"'{valueinput}' is not a valid Python value. Nothing was changed.")
        return

    rule = SETTING_RULES.get(setting_name)
    if rule:
        expected_type, low, high = rule
        if not isinstance(value, expected_type) or not (low <= value <= high):
            print(f"{setting_name} must be a whole number from {low} to {high}. Nothing was changed.")
            return

    # ... the file-writing code, but using !r ...
```

And when writing the value back, use `!r`:

```python
lines[i] = f"{setting_name} = {value!r}\n"
```

`!r` means "write the `repr()` of this value" — the form Python itself would print, which is
always valid Python. A string comes out as `'menlo'` *with* the quotes, so text settings work too.
Without `!r`, a string setting would be written as bare `menlo` and break the file in exactly the
same way as `big`.

### The idea to remember

**Never trust input, and validate at the boundary.** Anything that comes from outside your program
— a keyboard, a file, a network — is untrusted until you've checked it. And the place to check it
is the *boundary*, the moment it enters: not deep inside, and not "later."

There's a second idea here, which is more subtle and more valuable:

**Be extra careful when the failure destroys the tool you'd use to recover.** Writing bad data
into a config file is annoying. Writing bad data into a config file *that your program imports at
startup* means the program can't start, which means the built-in fix is unreachable. This class of
bug is sometimes called *bricking*, and it's why installers and updaters are written so
defensively.

A useful defensive extra: before writing, keep a copy of the old line, and if the editor fails to
start you at least have `Constants.py.backup` to restore from.

---

# Group 2 — The editor does the wrong thing

These don't crash, which makes them sneakier — the program keeps running and just quietly does
something you didn't ask for.

---

## 3. Tab ignores the selected text

**Where:** `KeyDetection.py:138-141`

### What goes wrong

Select the word `hello`, press Tab. In any other editor the selected text is replaced (or the
whole block is indented). Here, two spaces get inserted and `hello` stays where it was — and worse,
the selection highlight now covers *different characters than you selected*. If you then press
Backspace, it deletes text you never selected.

### Why it happens

Compare Tab with every other key that changes the text:

```python
# Typing a character — KeyDetection.py:57-63
if event.type == pygame.TEXTINPUT:
    undo(undo_stack, text, cursor_index, selection_start)
    if selection_start is not None:                        # <-- deletes the selection
        text, cursor_index = delete_selection(text, cursor_index, selection_start)
        selection_start = None                             # <-- clears the anchor
    text = text[:cursor_index] + event.text + text[cursor_index:]
```

Paste (`:83`), Backspace (`:100`) and Return (`:109`) all have that same middle block. Tab doesn't:

```python
elif event.key == pygame.K_TAB:
    undo(undo_stack, text, cursor_index, selection_start)
    text = text[:cursor_index] + "  " + text[cursor_index:]   # <-- straight to inserting
    cursor_index += 2
```

Now trace what the numbers do. You selected `hello`, so `selection_start = 0` and
`cursor_index = 5`. Tab inserts 2 characters and moves the cursor to `7`. But `selection_start` is
still `0` — nobody cleared it. The editor now believes you have characters 0 through 7 selected,
which is different text from what you highlighted.

### The fix

Add the same two-step that every other mutating branch has:

```python
elif event.key == pygame.K_TAB:
    undo(undo_stack, text, cursor_index, selection_start)
    if selection_start is not None:
        text, cursor_index = delete_selection(text, cursor_index, selection_start)
        selection_start = None
    text = text[:cursor_index] + "  " + text[cursor_index:]
    cursor_index += 2
```

### The idea to remember

**An invariant is a rule your program must always obey.** This one is:
*after any edit, `selection_start` is either `None` or a position that's still valid.*

Four branches obey it and one doesn't, and Python will never warn you, because nothing here is
"illegal" — it's just a rule that exists only in your head.

Two ways to make a rule like this harder to break:

1. **Write it down** as a comment where the state is defined, so future-you knows it exists.
2. **Make it impossible to skip** — if every mutation went through one function
   `replace_selection(state, new_text)`, there'd be nowhere to forget it.

That second option is what finding #14 is really about. Notice how a small bug and a big design
question turn out to be the same problem.

---

## 4. Auto-indent silently ignores tabs

**Where:** `KeyDetection.py:195`

### What goes wrong

Open any Python file that's indented with tabs (lots are). Put the cursor at the end of an indented
line and press Enter. The new line starts at column 0 — all the indentation is lost.

### Why it happens

```python
indent = " " * (len(last_line) - len(last_line.lstrip("  ")))
```

This hinges on a detail of `str.lstrip` that catches almost everyone once:

**`lstrip` takes a *set of characters*, not a prefix.** `lstrip("  ")` doesn't mean "strip two
spaces from the front." It means "strip any of the characters in this string." The string `"  "`
contains only one distinct character — a space — so `lstrip("  ")` is *identical* to `lstrip(" ")`.
The second space does nothing.

Try it in a Python shell — this is the fastest way to make the idea stick:

```python
>>> "\thello".lstrip("  ")     # tab-indented line
'\thello'                       # nothing stripped, so length difference is 0 → indent = ""
>>> "xyzabc".lstrip("cbazyx")  # every character is in the set...
''                              # ...so the whole thing goes
```

There's a second, quieter bug in the same line: even when it *does* find indentation, it rebuilds
it as `" " * n` — always spaces. So a tab-indented file would get converted to spaces line by line
even if the counting worked.

### The fix

Don't count and rebuild. **Find the whitespace and copy it exactly:**

```python
def auto_indent(text, cursor_index):
    lines = text[:cursor_index].split("\n")
    if not lines:
        return ""
    last_line = lines[-1]
    stripped = last_line.lstrip()                      # no argument: strips ALL whitespace
    indent = last_line[: len(last_line) - len(stripped)]   # the actual characters
    if stripped.rstrip().endswith(":"):
        indent += "  "
    return indent
```

`last_line[:n]` takes the real characters — tabs stay tabs, spaces stay spaces.

### The idea to remember

**When a built-in function surprises you, read its docs before working around it.** `lstrip` has
behaved this way since forever and it's documented clearly; the "obvious" reading is just wrong.
Python's `help()` works right in the shell:

```python
>>> help(str.lstrip)
```

And the deeper habit: **prefer copying the original to reconstructing it.** Every time you take
something apart and rebuild it (measure the indent, then make a new one out of spaces), you get the
chance to rebuild it slightly wrong. Slicing the original can't lose information.

---

## 5. Holding Backspace at the top of the file wipes your undo history

**Where:** `KeyDetection.py:100-107`

### What goes wrong

Put the cursor at the very start of the document, hold Backspace for a couple of seconds — nothing
is being deleted, so it feels harmless. Now press `Cmd+Z`. Nothing comes back. Your entire undo
history is gone.

### Why it happens

```python
elif event.key == pygame.K_BACKSPACE:
    undo(undo_stack, text, cursor_index, selection_start)   # <-- always runs
    if selection_start is not None:
        ...delete the selection...
    elif cursor_index > 0:
        ...delete one character...
```

`undo()` — which despite the name *saves* a snapshot rather than performing an undo — runs before
the code has decided whether anything will actually be deleted. At the top of the document, with
no selection, both conditions are false, nothing changes, but a snapshot gets saved anyway.

Now the arithmetic. `Main.py:25` sets `pygame.key.set_repeat(500, 50)` — after a 500ms delay, a
held key repeats every 50 milliseconds, so **20 events per second**. `UNDO_LIMIT` is 50. And
`undo()` throws away the oldest entry when the stack is full:

```python
def undo(undo_stack, text, cursor_index, selection_start):
    undo_stack.append((text, cursor_index, selection_start))
    if len(undo_stack) > UNDO_LIMIT:
        undo_stack.pop(0)     # <-- oldest real snapshot, discarded
```

50 entries ÷ 20 per second = **2.5 seconds** of holding a key that does nothing, and every real
snapshot has been pushed out by 50 identical useless ones.

### The fix

Save a snapshot only on the paths that actually change something:

```python
elif event.key == pygame.K_BACKSPACE:
    if selection_start is not None:
        undo(undo_stack, text, cursor_index, selection_start)
        text, cursor_index = delete_selection(text, cursor_index, selection_start)
        selection_start = None
    elif cursor_index > 0:
        undo(undo_stack, text, cursor_index, selection_start)
        text = text[:cursor_index - 1] + text[cursor_index:]
        cursor_index -= 1
```

### The idea to remember

**Do the check before the side effect, not after.** A *side effect* is anything a function does
beyond returning a value — writing to a list, drawing to the screen, saving a file. Here the side
effect (growing the undo stack) happened before the program knew whether it was warranted.

The general shape to watch for:

```python
record_that_something_happened()    # side effect
if something_should_happen():       # ...decision comes after. Backwards.
    do_it()
```

And a bonus lesson that costs nothing to learn now: **`undo()` is a bad name.** It doesn't undo —
it *saves a snapshot so that undo will work later*. `push_undo_snapshot()` would be honest, and
with an honest name, `push_undo_snapshot()` sitting above an `if` that might do nothing looks
wrong immediately. **Good names make bugs visible.**

---

## 6. Moving the window to another monitor breaks mouse clicks

**Where:** `Main.py:20` and `Main.py:51-52`

### What goes wrong

Start the editor on a Mac's built-in Retina screen, then drag the window onto an ordinary external
monitor. Now click in the middle of line 3 — the cursor lands somewhere around line 6. Every click
is roughly twice as far down as it should be.

### Why it happens

This is about **high-DPI displays**. A Retina screen packs 2 physical pixels into every 1 logical
pixel, so a window that reports itself as 1024 wide is really 2048 pixels of hardware. `scale` is
the ratio between the two:

```python
scale = screen.get_width() / window.size[0]     # Main.py:20 — 2.0 on Retina, 1.0 on a normal screen
```

Everything that draws multiplies by `scale`, and the font is built at `MAIN_FONT_SIZE * scale`.
That's all correct.

The problem is *when* it's calculated. Line 20 runs once, at startup. The resize handler is:

```python
elif event.type == pygame.WINDOWRESIZED:
    screen = window.get_surface()      # refreshes the surface...
                                       # ...but not scale, and not mainfont
```

Move to a 1× monitor and `screen.get_width()` halves, but `scale` is still `2.0` and `mainfont` is
still built at double size. `mouse_click` then doubles your pointer position (`KeyDetection.py:7-8`),
compares against a gutter at `int(45 * 2)`, and divides by a line height from the wrong-sized
font — so it converts your click into a document position using measurements from a screen you're
no longer looking at.

### The fix

Everything derived from the window has to be rebuilt when the window changes. Put it in one
function so it can't be done half-way:

```python
def rebuild_for_window():
    """Recompute everything that depends on the window's size or pixel density."""
    global screen, scale, mainfont, CV
    screen = window.get_surface()
    scale = screen.get_width() / window.size[0]
    mainfont = pygame.freetype.SysFont("menlo", int(MAIN_FONT_SIZE * scale))
    mainfont.antialiased = True
    mainfont.pad = True
    CV = CommandLine(mainfont, scale)

rebuild_for_window()          # at startup — replaces lines 18-20 and 37-41

# ...and in the event loop:
elif event.type == pygame.WINDOWRESIZED:
    rebuild_for_window()
```

Now the startup path and the resize path run *the same code*, so they can't drift apart.

(Those `global` statements are a hint that these variables want to live inside an object rather
than at module level — see #14.)

### The idea to remember

**Derived values must be recomputed whenever their inputs change.** `scale` isn't an independent
fact; it's *calculated from* the window. The moment you store a calculated value in a variable, you
have taken on a duty to keep it up to date, and every place the input can change is a place you
might forget.

This is one of the genuinely hard problems in programming — spreadsheets, React, and build systems
like `make` all exist largely to solve it. Two practical defences:

- **Recompute instead of storing**, when it's cheap enough.
- **If you must store it, funnel every update through one function** so there's only one place to
  get right.

---

## 7. Resizing the window while the command bar is open corrupts the display

**Where:** `Main.py:63-66`, `ComandVeiw.py:42-43` and `:137` (same shape at `OutputVeiw.py:28-29`)

### What goes wrong

Press `Esc`, resize the window, press `Esc` again to go back to editing. The editor draws stale or
garbled content until something else happens to trigger another resize.

### Why it happens

This is about how Python's variables actually work — worth taking slowly, because it's one of the
most useful things to properly understand.

Inside `ComandVeiw.open`, `screen` is a **parameter**. When `Main.py` calls
`CV.open(screen, clock, text, window)`, Python does *not* share the variable — it creates a new
local name inside the function that happens to point at the same surface object.

So when the resize handler runs:

```python
elif event.type == pygame.WINDOWRESIZED:
    screen = window.get_surface()      # ComandVeiw.py:43
```

...it points the **local** `screen` at the new surface. `Main.py`'s `screen` never hears about it.
And `open` only hands back the text:

```python
return editor_text                     # ComandVeiw.py:137
```

Back in `Main.py`, `screen` still refers to the *old* surface — which SDL has already replaced. The
drawing at `Main.py:68-71` goes onto a dead surface of the wrong size, so nothing you draw reaches
the screen.

The rule: **assigning to a parameter name rebinds it locally and is invisible to the caller.**
(Mutating an object *is* visible to the caller — `list.append` on a passed-in list works fine. The
difference between rebinding a name and mutating an object is worth ten minutes of your time.)

### The fix

Return the surface too, so the caller can update:

```python
# ComandVeiw.py, end of open()
return editor_text, screen

# Main.py
if openCV:
    text, screen = CV.open(screen, clock, text, window)
```

Or — better, and it fixes `OutputVeiw` at the same time — stop passing `screen` at all and let each
loop ask for it fresh each frame, since `window` is already being passed:

```python
screen = window.get_surface()      # first line inside the while loop
```

That way there's no stale copy to go out of date. This is #6's lesson again in a different costume:
don't store what you can recompute.

### The idea to remember

**Know exactly what a function call shares with its caller.** In Python:

- Rebinding a parameter (`screen = ...`) → local only, caller unaffected.
- Mutating the object (`my_list.append(...)`) → caller sees it.

That distinction explains a whole category of confusing bugs — including the one hiding in
`Main.py:54`, described in #14, which is the *same rule* biting from the opposite direction.

---

# Group 3 — Doing far more work than necessary

The editor works, but three pieces of it do a huge amount of redundant work every frame. At 60
frames per second, wasted work turns into visible lag.

Before this section, one concept you'll need:

> **Big-O notation** is a way of describing how work grows as input grows. **O(n)** means "double
> the input, double the work" — fine. **O(n²)** means "double the input, *quadruple* the work" —
> fine for 10 items, painful for 1000. You don't need the maths; you need the habit of asking
> *"if this file got 10× bigger, what happens to this loop?"*

---

## 8. `Help.txt` is read from disk 60 times a second, and only works from one directory

**Where:** `ComandVeiw.py:178-187`

Two separate problems on one line, which is a nice illustration of how bugs cluster.

### Problem A: the path is wrong

```python
with open("Help.txt", "r") as f:
```

A path without a directory is resolved against the **current working directory** — the folder your
terminal was in when you typed the command — *not* the folder the source file lives in. So:

```bash
cd ~/Developer/projects/TextEditor && python Main.py     # help works
cd ~ && python Developer/projects/TextEditor/Main.py     # "Help.txt not found."
```

The right answer is already in this exact file, seven lines from the top:

```python
CONSTANTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Constants.py")
```

`__file__` is the path of the source file that's currently running, so this always points at the
right place no matter where you launched from.

### Problem B: it's inside the render loop

`draw_help_panel` is called from inside `while active:` (`ComandVeiw.py:127`), so while the help
panel is on screen the file is **opened, read, decoded and split 60 times per second** — around
3,600 trips to the disk a minute, for a file that never changes.

### The fix

Read it once, when the `CommandLine` is created:

```python
HELP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Help.txt")

class CommandLine:
    def __init__(self, font, scale=1.0):
        self.font = font
        self.scale = scale
        self.output_view = OutputView(font, scale)
        try:
            with open(HELP_PATH, "r", encoding="utf-8") as f:
                self.help_lines = f.read().split("\n")
        except OSError:
            self.help_lines = ["Help.txt not found."]
```

Then `draw_help_panel` just uses `self.help_lines`.

### The idea to remember

**A drawing function should draw, and nothing else.** Once you've got a function that runs 60 times
a second, treat it as sacred: it should read from memory and put pixels on screen. Reading files,
doing network requests, or heavy computation inside it will always cause trouble.

The general pattern is **"load once, use many"** — do slow setup work when things are created, not
when they're displayed. And the related habit: when you find yourself writing a bare filename in
`open()`, stop and ask "relative to *what*?" The answer is almost never what you want.

---

## 9. Syntax highlighting rescans every token in the file, for every line, every frame

**Where:** `Letters.py:137-149`

### What goes wrong

Typing gets laggy on large files.

### Why it happens

`DrawLineTokens` colours one line, and it starts by looking at *every token in the entire document*:

```python
def DrawLineTokens(self, screen, font, line, line_start, text_x, current_y):
    colors = [MAIN_FONT_WHITE] * len(line)        # new list allocated every call

    for start_flat, end_flat, color in self.tokens:   # <-- ALL tokens, for ONE line
        ...
```

And it's called once per visible line, from the loop at `Letters.py:88`. So:

```
tokens in document  ×  visible lines  ×  frames per second
```

For a 1000-line Python file, that's roughly 5,000 tokens × ~50 visible lines = **250,000 loop
iterations to draw one frame**, times 60 frames per second — about **15 million iterations a
second** to colour 50 lines of text. Nearly all of it is checking tokens that belong to lines that
aren't even on screen.

### The fix

Sort the tokens into per-line buckets **once**, then hand each line only its own tokens. `Main.py`
already has the perfect place for it, right where tokens are cached:

```python
def group_tokens_by_line(tokens, text):
    """Return a list where entry i holds the tokens on line i."""
    line_starts = []
    pos = 0
    for line in text.split("\n"):
        line_starts.append(pos)
        pos += len(line) + 1                      # +1 for the newline

    buckets = [[] for _ in line_starts]
    for start_flat, end_flat, color in tokens:
        for row, line_start in enumerate(line_starts):
            line_end = line_start + len(text.split("\n")[row])
            if start_flat <= line_end and end_flat >= line_start:
                buckets[row].append((start_flat, end_flat, color))
    return buckets
```

```python
# Main.py — inside the existing "has the text changed?" check
if text != last_tokenized_text:
    cached_tokens = tokenize_text(text)
    tokens_by_line = group_tokens_by_line(cached_tokens, text)
    last_tokenized_text = text
```

Now each line looks at maybe 5 tokens instead of 5,000, and the grouping only happens when the text
actually changes — which is at most once per keystroke, not 60 times a second.

(The sketch above is deliberately simple so it's easy to follow; `text.split("\n")` inside the loop
is itself wasteful. Tidying that up is a good exercise — see the end of the document.)

### The idea to remember

**Do work once, at the moment the data changes — not every time you look at it.**

You *already* applied this idea at `Main.py:59-61` when you cached the tokenizer. This is the same
insight, one level deeper: the tokens are cached, but the *organisation* of those tokens is being
redone from scratch on every frame. Caching the expensive step but not the arranging step is a very
common half-finished optimisation.

The general technique is called **indexing** — arranging data in advance so that lookups are fast.
It's the same idea as the index at the back of a book: you could scan all 400 pages for the word
"pygame" every time, or you could build the index once.

---

## 10. Clicking and dragging measures the same text thousands of times

**Where:** `KeyDetection.py:28-40` and `KeyDetection.py:160-162`

### What goes wrong

Dragging to select on a long line makes the frame rate drop.

### Why it happens — part 1: the measuring loop

To work out which character you clicked, `mouse_click` measures the width of the line up to
character 1, then up to character 2, then up to character 3...

```python
for i in range(len(line) + 1):
    sub_text = line[:i]
    width = font.get_rect(sub_text).width      # re-measures from the start, every time
    ...
```

Measuring text isn't free — the font engine has to shape each glyph. So finding column 300 means
measuring 1 character, then 2, then 3, ... up to 300: about **45,000 character measurements** for
one click. That's the O(n²) shape from the box above. (The `else: break` at line 40 helps — it
stops once the distance starts growing — but it only limits how far it goes, not the repeated
re-measuring from position 0.)

### Why it happens — part 2: it runs even when the mouse hasn't moved

```python
if is_dragging:
    mouse_pos = pygame.mouse.get_pos()
    cursor_index = mouse_click(mouse_pos, text, font, scroll_x, scroll_y, scale)
```

This is outside the event loop, so it runs on **every frame** while the button is held — including
all the frames where the mouse is sitting perfectly still and the answer is guaranteed to be
identical to last frame's.

### The fix

**First**, exploit something you already know: `Main.py:37` uses `SysFont("menlo", ...)`, and Menlo
is a **monospace** font — every character is exactly the same width. So there's no need to search
at all. It's one division:

```python
char_width = font.get_rect("M").width
col = round(doc_x / char_width)
col = max(0, min(len(line), col))          # keep it inside the line
```

That's 45,000 measurements replaced by one measurement and one division.

**Second**, skip the work when nothing has changed:

```python
if is_dragging:
    mouse_pos = pygame.mouse.get_pos()
    if mouse_pos != last_mouse_pos:          # only recompute when it actually moved
        cursor_index = mouse_click(mouse_pos, text, font, scroll_x, scroll_y, scale)
        last_mouse_pos = mouse_pos
```

### The idea to remember

Three ideas, and they're three of the most useful ones in performance work:

1. **Use what you know about your data.** The general solution — search every position — is correct
   for *any* font. But you don't have any font, you have a monospace font, and that turns a search
   into arithmetic. Special cases are often dramatically faster than general ones.
2. **Don't recompute an answer that can't have changed.** If the inputs are identical, so is the
   output. (This trick has a name: **memoisation**.)
3. **Watch for hidden costs inside loops.** `line[:i]` looks like nothing, but it copies a string,
   and `font.get_rect()` looks like a lookup but does real work. The expensive part of a slow loop
   is usually a call that *looks* cheap.

Worth noting: if you later add support for non-monospace fonts, the fast path stops being valid.
That's fine — but leave a comment saying *why* the division works, so future-you knows what
assumption you're relying on.

---

# Group 4 — Design: code that works but is getting hard to change

Nothing here is broken today. These are about the code becoming harder to change safely as it
grows — which matters, because you're going to keep adding features.

---

## 11. Modifier keys are read at the wrong moment

**Where:** `KeyDetection.py:52-55`

### What goes wrong

Occasionally `Cmd+V` doesn't paste, or a run of arrow keys unexpectedly selects text. It feels
random, which is the worst kind of bug.

### Why it happens

```python
for event in events:
    mods = pygame.key.get_mods()      # "what keys are held RIGHT NOW?"
```

`events` is a *queue* — a list of things that already happened, possibly a while ago. But
`get_mods()` always answers about the present moment. So each past event is being judged against
the current state of the keyboard.

Most of the time the gap is a few milliseconds and nobody notices. But it becomes reliable and
visible after anything that blocks the program — most obviously the `run` command (#12), which can
freeze everything for 10 seconds. All the keys you pressed during the freeze arrive at once, and
all of them get evaluated against whatever you happen to be holding at that instant.

Press `Cmd+V` and let go of `Cmd` before the frame is processed, and the paste branch at line 83
never fires — the event says "V", but `get_mods()` says "no Cmd", so it's treated as typing a
letter `v`.

### The fix

Keyboard events carry a snapshot of the modifiers as they were *when the event happened*, in
`event.mod`:

```python
elif event.type == pygame.KEYDOWN:
    shift_hold = event.mod & pygame.KMOD_SHIFT
    cmd_held = event.mod & pygame.KMOD_META
    option_held = event.mod & pygame.KMOD_ALT
```

One nuance worth knowing: **mouse events don't have `.mod`**, so the `MOUSEBUTTONDOWN` branch at
line 143 still needs `pygame.key.get_mods()`. That's fine — mouse clicks are processed close enough
to when they happened. Keep the `get_mods()` call, just move it into the mouse branch where it
belongs.

### The idea to remember

**An event carries its own context; don't go looking for that context somewhere else.** The event
already knows what was true when it happened. Asking a global "what's true now?" throws that away
and replaces it with a guess.

This is a small example of a big idea: **global mutable state is hard to reason about.**
`pygame.key.get_mods()` is a window into a value that changes underneath you at unpredictable
times, which is exactly why the bug is intermittent. Data passed explicitly — like `event.mod` —
holds still while you work with it.

---

## 12. Running code freezes the whole editor

**Where:** `ComandVeiw.py:62-65`, `Runner.py:14-20`

### What goes wrong

Type `run` on a program that takes a while — `time.sleep(10)`, or an infinite loop — and the editor
completely stops. No cursor blink, no response to clicks, macOS shows the spinning beachball. There's
no way to cancel and nothing on screen explaining what's happening.

### Why it happens

`subprocess.run(...)` is **blocking** — it waits for the other program to finish before returning:

```python
result = subprocess.run([sys.executable, temp_path], capture_output=True, text=True, timeout=timeout)
```

Meanwhile, everything the editor does — drawing, reading events, blinking the cursor — happens in
one loop, on one thread. While `subprocess.run` waits, that loop isn't running. No `window.flip()`,
no `pygame.event.get()`. To the operating system, an app that stops collecting events is an app
that has hung, so macOS shows the beachball. It's not wrong — the app really has stopped
responding.

### The fix

Start the subprocess on a separate **thread**, and let the main loop keep drawing while it waits:

```python
import threading

result_box = {}      # a shared box the thread can put its answer in

def worker():
    result_box["output"] = run_code(editor_text)

thread = threading.Thread(target=worker, daemon=True)
thread.start()

while thread.is_alive():
    for event in pygame.event.get():
        pass                          # keep draining events so the OS knows we're alive
    screen.fill(MAIN_BACKGROUND)
    self.draw_command_bar(screen, state, "Running…", "", 0)
    window.flip()
    clock.tick(60)

self.output_view.open(screen, clock, result_box["output"], window)
```

`daemon=True` means "don't keep the program alive just for this thread" — so quitting the editor
won't hang waiting for a runaway script.

**A caution worth taking seriously:** threads are genuinely tricky, and this is the one finding in
the document that could introduce *new* bugs. The rule that keeps you safe here is that the worker
thread touches exactly one shared thing (`result_box`) and only writes to it once, at the very end.
The moment two threads read and write the same data at overlapping times, you're in a much harder
world (look up **race conditions** when you're curious). Keep the shared surface tiny.

If threads feel like too much right now, that's a completely reasonable call — a simpler
improvement is to draw a "Running…" screen and call `window.flip()` *before* starting the
subprocess, so at least the user knows what's happening.

### The idea to remember

**Never block the loop that draws the screen.** Almost every interactive program — games, browsers,
phone apps — has one loop responsible for staying responsive, and the cardinal rule is that nothing
slow may happen inside it. Slow work goes somewhere else, and the loop checks on it.

Every UI framework you'll ever use has a version of this rule, usually phrased as "don't block the
main thread." Learning it here, on your own program, is a really good place to learn it.

---

## 13. The README describes three things the code doesn't do

**Where:** `README.md:8`, `:51`, `:94`

Documentation that has drifted away from the code is worse than no documentation, because people
trust it.

**1. "sandboxed subprocess" (lines 8 and 140) — this one actually matters.**

A **sandbox** is a restricted environment where code can't touch the filesystem, the network, or
anything else outside its box. `Runner.py:15-20` has none of that:

```python
subprocess.run([sys.executable, temp_path], capture_output=True, text=True, timeout=timeout)
```

This starts an ordinary Python process with **exactly the same permissions as the editor** — it can
read and delete your files, open network connections, anything you can do. The only limit is
`timeout`, which stops it running forever but doesn't restrict what it does while running.

That's a completely normal thing for a program like this to do — it's the same as running
`python file.py` in a terminal. The problem is only the word "sandboxed," because someone who reads
that might open a `.py` file a stranger sent them and hit `run`, believing they're protected. They
aren't.

The honest fix is one word:

> Runs the code currently in the editor in a **separate process** with a configurable timeout.
> Note: the code runs with your full user permissions — only run code you trust.

(Real sandboxing is genuinely hard — it needs OS-level features like containers or seccomp. Not
having one is fine. Claiming one isn't.)

**2. "scrollable panel" for help (line 94)** — `draw_help_panel` has no scrolling. At
`ComandVeiw.py:222-225` it just stops drawing when it runs out of room:

```python
if y + line_height > bottom_limit:
    break
```

So on a short window, help is silently cut off with no way to see the rest. Either implement
scrolling (`OutputVeiw.py:34-37` already shows how, with `scroll_offset`) or fix the README. Note
that the README's claim about the **output** screen being scrollable *is* accurate — it's only the
help panel that isn't.

**3. "called out in a comment at the top of the file" (line 51)** — the README tells Windows/Linux
users to change `KMOD_META` to `KMOD_CTRL` and says there's a comment explaining it in
`KeyDetection.py`. There isn't; the most recent commit removed it. The README now points at
something that doesn't exist.

### The idea to remember

**Docs drift, because nothing forces them to stay true.** Change code and the tests complain;
change code and the README says nothing at all.

Two habits that help:

- **When you change behaviour, grep the README** for words related to what you changed. Ten
  seconds, catches most of these.
- **Be strictest about claims that affect safety.** "Scrollable" being wrong is a small annoyance.
  "Sandboxed" being wrong could cause real harm — and a claim about safety is a promise to whoever
  reads it.

---

## 14. `detectkey` has too many parameters, and it's already caused a bug

**Where:** `KeyDetection.py:48`, `Main.py:54-57`

### What's happening

```python
def detectkey(events, text, cursor_index, selection_start, undo_stack, screen,
              scroll_x, scroll_y, font, scale, is_dragging):
    ...
    return text, cursor_index, selection_start, undo_stack, openCV, is_dragging
```

Eleven parameters in, six values out. That grew honestly — mouse support needed `scroll_x`,
`scroll_y`, `font`, `scale` and `is_dragging`, and adding them to the signature was the obvious
move. But every future feature makes it worse, and the order is unenforceable: swap `scroll_x` and
`scroll_y`, or `font` and `scale`, and Python will happily accept it and fail confusingly, deep
inside `mouse_click`.

### The bug it has already caused

Look carefully at `Main.py:54-57`:

```python
text, cursor_index, selection_start, undo_stack, openCV, is_dragging = detectkey(
    events, text, cursor_index, selection_start, undostack, screen,
#                                               ^^^^^^^^^ passes "undostack"
    scroll_x, scroll_y, mainfont, scale, is_dragging
)
```

It passes `undostack` and unpacks the result into `undo_stack`. **Two different names.** There are
now two module-level variables in `Main.py` for what should be one thing.

Why doesn't this break? Because of the naming rule from #7. `undo()` *mutates* the list
(`undo_stack.append(...)`) rather than rebinding it, so both names point at the same list object
and everything works. And `undo_stack` — the newly created one — is never read by anything.

So this is a bug that currently has no symptom. It's held together by a coincidence. The day
someone writes `undo_stack = []` to clear the history, or returns a new list instead of mutating
the old one, the two names quietly become two different lists and undo starts losing entries with
no obvious cause.

Fixing it right now is trivial — make both names `undo_stack`. But the reason it happened is the
eleven-parameter signature: with that many things in flight, a typo in one of them is invisible.

### The fix

Put the editor's state in one object. A **dataclass** is Python's shortcut for "a thing that holds
some named values":

```python
from dataclasses import dataclass, field

@dataclass
class EditorState:
    text: str = ""
    cursor_index: int = 0
    selection_start: int | None = None
    undo_stack: list = field(default_factory=list)
    is_dragging: bool = False
    scroll_x: int = 0
    scroll_y: int = 0
```

(`field(default_factory=list)` means "give each new `EditorState` its own fresh list." Using
`undo_stack: list = []` would make *every* `EditorState` share one list — a classic Python trap
worth knowing about.)

Then:

```python
def detectkey(events, state, font, scale):
    ...
    state.cursor_index = ...        # change it in place
    ...
    return openCV                   # only the one thing the caller needs
```

Four parameters instead of eleven. One return value instead of six. And no way to get the order
wrong, because there is no order.

### The idea to remember

**When a function takes lots of parameters, that's usually a message: some of them belong together.**
`text`, `cursor_index`, `selection_start`, `undo_stack`, `scroll_x`, `scroll_y` and `is_dragging`
aren't seven unrelated things — they're one thing: *the state of the editor*. The code hasn't got a
name for that concept yet, so it's being passed around in pieces.

This is one of the most useful skills in programming: **noticing when a group of variables that
always travel together is secretly an object waiting to be named.** Once `EditorState` exists,
things get easier in ways that aren't obvious yet:

- Undo becomes "save a copy of the state" instead of a hand-picked tuple.
- Testing becomes possible — build an `EditorState`, call `detectkey` with fake events, check what
  changed. Right now you can't test it at all, partly because it reaches out to
  `pygame.key.get_mods()` (#11) and `pygame.mouse.get_pos()` (line 161) from inside.
- The `global` statements in #6's fix stop being necessary.

Notice how many findings converge here: #3 (a rule one branch forgot), #6 (`global`), #11 (hidden
global reads), and this one. **When several unrelated-looking bugs all point at the same place,
that place is usually the real problem.**

---

## 15. The same layout maths is written out in four places

**Where:** `KeyDetection.py:12-13` vs `Letters.py:19-20`

These two pairs of lines are in different files, and they are identical:

```python
# Letters.py:19-20 — used for DRAWING text
text_x = int(45 * self.scale)
start_y = int(25 * self.scale)

# KeyDetection.py:12-13 — used for figuring out WHERE YOU CLICKED
text_x = int(45 * scale)
start_y = int(25 * scale)
```

They have to agree, because one turns a character position into a pixel and the other turns a pixel
back into a character position. They're two halves of the same conversion.

But nothing makes them agree. Widen the gutter in `Letters.py` — the natural place to change it,
since that's the drawing code — and the text moves while clicking keeps aiming at the old position.
Every click lands on the wrong column, with no error message. The program doesn't crash; it just
gets quietly, confusingly wrong.

The same duplication has happened with "convert a flat index into (row, column)," which now exists
in **four** places:

- `KeyDetection.mouse_click:42-44`
- `KeyDetection.move_vertical:179-183`
- `Letters.draw:36-42`
- `TokeniseLogic.get_line_starts:7-14`

### The fix

One module that owns layout, used by everyone:

```python
# Layout.py
GUTTER_WIDTH = 45
TOP_MARGIN = 25

def text_origin(scale):
    """Top-left pixel where document text starts."""
    return int(GUTTER_WIDTH * scale), int(TOP_MARGIN * scale)

def index_to_row_col(text, index):
    """Turn a flat character index into (row, column)."""
    before = text[:index]
    row = before.count("\n")
    col = index - (before.rfind("\n") + 1)
    return row, col

def row_col_to_index(text, row, col):
    """Turn (row, column) back into a flat character index."""
    lines = text.split("\n")
    row = max(0, min(row, len(lines) - 1))
    col = max(0, min(col, len(lines[row])))
    return sum(len(lines[r]) + 1 for r in range(row)) + col
```

`index_to_row_col` above is also a nice example of #10's lesson — `count` and `rfind` do the job in
two library calls instead of a Python loop.

### The idea to remember

**Single source of truth.** Every fact should be written down in exactly one place. If it's written
twice, the two copies will eventually disagree — not maybe, *eventually*. And duplicated facts fail
silently, because there's no error when copies drift apart; the program just starts giving wrong
answers.

The rule of thumb is "**Don't Repeat Yourself**" (DRY), and it's one of the most quoted ideas in
programming. But the useful version is narrower than "never write similar-looking code twice."
Ask: **if this fact changed, how many places would I have to edit?** If the answer is more than
one, and forgetting one of them would break things, that's real duplication worth removing. Two
lines that merely look similar but change for different reasons are fine left alone.

---

# Group 5 — Smaller things

Not urgent, but each teaches something.

### No `.gitignore` — the most likely accident in this repo

`git ls-files` shows 11 tracked files, which is right. But the folder also contains an untracked
`env/` virtualenv (thousands of files, tens of megabytes), a `__pycache__/` folder, and two
unrelated scratch files (`cassidoo.py`, `cassidoo-2026-07-27.py`).

One `git add .` commits all of it. Committed files are hard to fully remove from git history later,
so this is worth doing today:

```gitignore
# Virtual environment — recreated from requirements, never committed
env/
venv/

# Python's compiled bytecode cache — generated automatically
__pycache__/
*.pyc
```

**The idea:** commit *sources*, never *generated files*. If a file can be recreated by running a
command, it doesn't belong in git. `__pycache__` is regenerated by Python automatically; `env/` is
rebuilt with `pip install`. Committing them makes the repo huge and creates conflicts.

### Arrow keys with text selected

`KeyDetection.py:118-136` — with text selected, pressing Left moves the cursor back by one
character. Every other editor **collapses** the selection: Left puts the cursor at the selection's
left edge, Right at the right edge. Try it in any editor you use — it's a nice small feature to add,
and a good exercise in noticing conventions you've absorbed without ever being taught.

### Up/Down forgets which column you were in

`move_vertical` (`KeyDetection.py:175-189`) uses `min(col, len(target_line))`, so passing through a
short line permanently loses your original column:

```
This is a long line of text          cursor at column 30
x                                    Down → column 1 (line is short)
Another long line of text here       Down again → still column 1. Column 30 is gone forever.
```

Real editors remember a **goal column**: the column you *want*, kept separate from where the cursor
actually is, and only reset when you move horizontally. Adding `goal_column` is much easier once
`EditorState` (#14) exists — which is a nice demonstration of why the refactor pays off.

### Two measurement methods that can disagree

In `Letters.py`, `DrawLineTokens` computes its x-position by adding up the widths of each coloured
run (`x_offset += font.get_rect(segment).width`, line 159), while the cursor and selection measure
the whole prefix in one call (`font.get_rect(sub_text).width`, lines 82 and 93). Because of how
fonts handle spacing between characters, `width("ab") + width("cd")` isn't always exactly
`width("abcd")`, so on heavily-coloured lines the cursor can drift a pixel or two away from the
text. Same lesson as #15: **one way to measure, used everywhere.**

### Spelling

`ComandVeiw.py` and `OutputVeiw.py` — both are misspelled ("Command", "View"). Every `import` line
in the project has to repeat the typo. Renaming is a two-minute job now and gets slower with every
commit that mentions them:

```bash
git mv ComandVeiw.py CommandView.py
git mv OutputVeiw.py OutputView.py
# then fix the imports in Main.py and ComandVeiw.py
```

**The idea:** names are read far more often than they're written. Fix them while it's cheap.

### `KeyDetection.py` has no trailing newline

Most tools expect text files to end with a newline; without one, git shows `\ No newline at end of
file` and some tools mis-handle the last line. Most editors can be configured to add it
automatically.

---

# Understanding `Runner.py`

`Runner.py:9` has this comment:

> *"Note: this section was writen with AI as I am not comfident with this section of python, I am
> still trying to learn and futrue changes will be done by me"*

Being upfront about that is genuinely good practice — professionals note where code came from, and
plenty of code review time is spent asking "does the author actually understand this?" Since the
answer here is honest, here's the walkthrough, line by line.

```python
with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as temp_file:
    temp_file.write(code_string)
    temp_path = temp_file.name
```

Python can only run a *file*, and the editor's code lives in a string in memory. So it's written to
a temporary file first. `NamedTemporaryFile` picks a safe unique filename in the OS's temp folder,
so two runs can't collide. `delete=False` is the important flag: normally the file is deleted the
moment it's closed, but it needs to survive long enough to be run — which is why the code deletes
it by hand later. `suffix=".py"` just makes it look like a Python file.

```python
result = subprocess.run(
    [sys.executable, temp_path],
    capture_output=True,
    text=True,
    timeout=timeout,
)
```

A **subprocess** is a separate program launched by yours, running independently.

- `sys.executable` is the full path to the Python interpreter *currently running the editor*. Using
  it (rather than the string `"python"`) guarantees the code runs under the same Python — including
  the same virtualenv. Using `"python"` would depend on the shell's `PATH` and could pick a
  different, wrong Python.
- The list `[sys.executable, temp_path]` is the command, split into pieces. Passing a list rather
  than one string means the OS never has to parse it, so spaces in filenames can't break anything —
  and, more importantly, nothing in a filename can be interpreted as a shell command. (That class
  of bug is called **shell injection**, and passing a list is how you avoid it.)
- `capture_output=True` collects the program's `stdout` and `stderr` instead of letting them go to
  the terminal, so the editor can display them.
- `text=True` decodes the output from raw bytes into a `str`. Without it, you'd get `b'hello'`
  instead of `'hello'`.
- `timeout=timeout` kills the program if it runs too long — the protection against infinite loops.

```python
output = result.stdout
if result.stderr:
    if output and not output.endswith("\n"):
        output += "\n"
    output += result.stderr
```

Programs have two output streams: `stdout` for normal output and `stderr` for errors. This joins
them into one block for display, adding a newline first so error text doesn't get stuck onto the
end of the last `print`.

```python
finally:
    try:
        os.remove(temp_path)
    except OSError:
        pass
```

`finally` runs **no matter what** — normal return, timeout, or unexpected crash — so the temp file
always gets cleaned up. The inner `try/except OSError` handles "what if deleting fails too?" (file
already gone, permissions). Since there's nothing sensible to do about that, it's ignored.

This is careful code, and it's worth understanding rather than just keeping. If you want to prove
to yourself that you've got it, try #12's threading change — it requires understanding this file,
and it fixes a real bug.

---

# Suggested order of work

Roughly easiest-and-most-valuable first:

| Step | Findings | Why this order |
|---|---|---|
| **1** | #1, #2 | They destroy work. Both are small. Do them today. |
| **2** | #3, #4, #5 | Small, self-contained correctness fixes. Each is a few lines. |
| **3** | #13 | Update the README — especially the "sandboxed" claim. Costs minutes. |
| **4** | #6, #7 | Do these together — both are "rebuild what depends on the window." |
| **5** | #8, #15 | Move `Help.txt` to load-once, and extract a `Layout.py`. Good practice at tidying without changing behaviour. |
| **6** | #14 | The `EditorState` refactor. Bigger, but makes everything after it easier. |
| **7** | #9, #10, #11 | Much simpler once `EditorState` exists. |
| **8** | #12 | Threading last — it's the trickiest, and worth doing when you're not also changing other things. |

**A tip that matters more than the order:** do these **one at a time**, and make a git commit after
each one, with a message saying what it fixed. If a change turns out to break something, you can
look at exactly one small commit instead of hunting through a big mixed-up one. That's the whole
reason commits exist.

Notice too that #6 sits above #14 deliberately: do the small fix first, and *then* the refactor
that would have prevented it. Getting the behaviour right before restructuring means you always
know whether it still works.

---

# Glossary

Terms used above, worth being able to use in a sentence:

| Term | Meaning |
|---|---|
| **Big-O notation** | Shorthand for how work grows with input size. O(n) = proportional; O(n²) = quadruples when input doubles. |
| **Blocking** | A call that doesn't return until it's finished. Fine in a script, disastrous in a UI loop. |
| **Bricking** | Breaking something so badly that the tool you'd use to fix it no longer works. |
| **Caching / memoisation** | Saving a computed answer so you don't compute it again. |
| **Dataclass** | Python shortcut for a class that mainly holds named values. |
| **DRY** | "Don't Repeat Yourself" — every fact lives in exactly one place. |
| **Event loop** | The loop that reads input, updates state and draws, over and over. |
| **Global state** | Data reachable from anywhere, changeable by anyone. Convenient, and a common source of confusing bugs. |
| **Indexing** | Arranging data in advance so lookups are fast. Like the index in a book. |
| **Invariant** | A rule that must always hold — e.g. "`selection_start` is `None` or a valid position." |
| **Race condition** | A bug where the answer depends on which of two concurrent things happens first. |
| **Rebinding vs mutating** | `x = [...]` points a name at a new object (invisible to callers); `x.append(...)` changes the existing object (visible to callers). |
| **Refactoring** | Changing how code is structured without changing what it does. |
| **Sandbox** | A restricted environment where code can't reach the filesystem, network, etc. |
| **Side effect** | Anything a function does beyond returning a value. |
| **Single source of truth** | One authoritative place for each fact. |
| **State machine** | A design where the program is in one named state at a time, with defined transitions. You already used one in `ComandVeiw.py`. |
| **Subprocess** | A separate program launched by your program. |
| **Thread** | A second line of execution inside one program, running alongside the main one. |
| **Validation** | Checking that input is acceptable before using it. |

---

# Exercises

Optional, roughly in increasing difficulty. Each one is a real improvement, not busywork.

1. **Prove the `lstrip` bug to yourself.** Open a Python shell and try
   `"\thello".lstrip("  ")`, then `"  hello".lstrip("  ")`. Explain in one sentence why one strips
   and the other doesn't.

2. **Find the third missing case.** #3 shows Tab forgetting to handle the selection. There's
   another key that changes text — check `Cmd+X` at `KeyDetection.py:74-81` against the pattern.
   Does it obey the invariant? (It does — but check it yourself rather than taking my word for it.
   Verifying a claim is the actual skill.)

3. **Add a "reset settings" escape hatch.** Even with #2 fixed, being able to type
   `settings reset` and restore `Constants.py` to known-good defaults is a good safety net. Where
   should the defaults live so they *can't* be corrupted by the settings command?

4. **Improve the `group_tokens_by_line` sketch in #9.** The version above calls
   `text.split("\n")` inside a loop, which does exactly the kind of repeated work #10 warns about.
   Rewrite it to split once. Then work out its Big-O and compare it to the current code.

5. **Implement the goal column** for Up/Down (Group 5). Do it *after* #14 and notice how much
   easier `EditorState` makes it.

6. **Write the first test.** Once `EditorState` exists, write a plain function that takes a state
   and a list of fake events, runs `detectkey`, and checks the result — no window, no pygame
   display. Start with one test for the Tab bug from #3 that would have failed before the fix and
   passes after. That single test is the moment the project starts being able to defend itself.
