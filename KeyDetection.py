import pygame
import pyperclip
from Constants import UNDO_LIMIT

def detectkey(events, text, cursor_index, selection_start, undo_stack, screen):
    openCV = False
    
    for event in events:
        mods = pygame.key.get_mods()
        shift_hold = mods & pygame.KMOD_SHIFT
        cmd_held = mods & pygame.KMOD_META #FOR WINDOWS/LINUX USERS: cange to KMOD_CTRL for it to work
        option_held = mods & pygame.KMOD_ALT

        if event.type == pygame.TEXTINPUT:
            undo(undo_stack, text, cursor_index, selection_start)
            if selection_start is not None:
                    text, cursor_index = delete_selection(text, cursor_index, selection_start)
                    selection_start = None
            text = text[:cursor_index] + event.text + text[cursor_index:]
            cursor_index += len(event.text)
        
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                openCV = True

            elif cmd_held and event.key == pygame.K_c:
                if selection_start is not None:
                    start, end = sorted((selection_start, cursor_index))
                    pyperclip.copy(text[start:end])

            elif cmd_held and event.key == pygame.K_x:
                if selection_start is not None:
                    undo(undo_stack, text, cursor_index, selection_start)
                    start, end = sorted((selection_start, cursor_index))
                    pyperclip.copy(text[start:end])
                    text = text[:start] + text[end:]
                    cursor_index = start
                    selection_start = None

            elif cmd_held and event.key == pygame.K_v:
                undo(undo_stack, text, cursor_index, selection_start)
                if selection_start is not None:
                    text, cursor_index = delete_selection(text, cursor_index, selection_start)
                    selection_start = None 
                pasted = pyperclip.paste()
                text = text[:cursor_index] + pasted + text[cursor_index:]
                cursor_index += len(pasted)

            elif cmd_held and event.key == pygame.K_a:
                selection_start = 0
                cursor_index = len(text)

            elif cmd_held and event.key == pygame.K_z:
                if undo_stack:
                    text, cursor_index, selection_start = undo_stack.pop()

            elif event.key == pygame.K_BACKSPACE:
                undo(undo_stack, text, cursor_index, selection_start)
                if selection_start is not None:
                    text, cursor_index = delete_selection(text, cursor_index, selection_start)
                    selection_start = None
                if cursor_index > 0:
                    text = text[:cursor_index - 1] + text[cursor_index:]
                    cursor_index -= 1
                
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                undo(undo_stack, text, cursor_index, selection_start)
                if selection_start is not None:
                    text, cursor_index = delete_selection(text, cursor_index, selection_start)
                    selection_start = None
                indent = auto_indent(text, cursor_index)
                text = text[:cursor_index] + "\n" + indent + text[cursor_index:]
                cursor_index += 1 + len(indent)

            elif event.key == pygame.K_LEFT:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                elif option_held:
                    cursor_index = word_left(text, cursor_index)
                else:
                    cursor_index = max(0, cursor_index - 1)

            elif event.key == pygame.K_RIGHT:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                elif option_held:
                    cursor_index = word_right(text, cursor_index)
                else:
                    cursor_index = min(len(text), cursor_index + 1)

            elif event.key == pygame.K_UP:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                else:
                    cursor_index = move_vertical(text, cursor_index, -1)

            elif event.key == pygame.K_DOWN:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                else:
                    cursor_index = move_vertical(text, cursor_index, 1)

            elif event.key == pygame.K_TAB:
                undo(undo_stack, text, cursor_index, selection_start)  
                text = text[:cursor_index] + "  " + text[cursor_index:]
                cursor_index += 2


    return text, cursor_index, selection_start, undo_stack, openCV

def delete_selection(text, cursor_index, selection_start):
    start, end = sorted((selection_start, cursor_index))
    return text[:start] + text[end:], start

def undo(undo_stack, text, cursor_index, selection_start):
    undo_stack.append((text, cursor_index, selection_start))
    if len(undo_stack) > UNDO_LIMIT:
        undo_stack.pop(0)

def move_vertical(text, cursor_index, direction):
    lines = text.split("\n")

    current_count = 0
    row, col = 0, 0
    for i, line in enumerate(lines):
        line_length = len(line)
        if current_count <= cursor_index <= current_count + line_length:
            row = i
            col = cursor_index - current_count
            break
        current_count += line_length + 1

    target_row = row + direction
    if 0 <= target_row < len(lines):
        target_col = min(col, len(lines[target_row]))
        
        new_index = sum(len(lines[r]) + 1 for r in range(target_row)) + target_col
        return new_index
        
    return cursor_index

def auto_indent(text, cursor_index):
    textbeforecursor =  text[:cursor_index]
    lines = textbeforecursor.split("\n")
    if not lines:
        return ""

    last_line = lines[-1]
    frontspaces = len(last_line) - len(last_line.lstrip("  "))
    indent = " " * frontspaces

    if last_line.strip().endswith(":"):
        indent += "  "

    return indent

def word_left(text, cursor_index):
    if cursor_index == 0:
        return 0
    while cursor_index > 0 and text[cursor_index - 1].isspace():
        cursor_index -= 1
    while cursor_index > 0 and not text[cursor_index - 1].isspace():
        cursor_index -= 1
    return cursor_index

def word_right(text, cursor_index):
    length = len(text)
    if cursor_index == length:
        return length
    while cursor_index < length and not text[cursor_index].isspace():
        cursor_index += 1
    while cursor_index < length and text[cursor_index].isspace():
        cursor_index += 1
    return cursor_index