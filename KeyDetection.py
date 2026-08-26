import pygame
import pyperclip
from Constants import UNDO_LIMIT

def mouse_click(pos, text, font, scroll_x, scroll_y, scale, top_offset=0):
    mx, my = pos
    mx *= scale
    my *= scale

    line_height = font.get_sized_height()

    text_x = int(45 * scale)
    start_y = int(25 * scale) + top_offset

    doc_x = mx + scroll_x - text_x
    doc_y = my + scroll_y - start_y
    
    if doc_y < 0:
        return 0
        
    lines = text.split("\n")
    row = int(min(doc_y // line_height, len(lines) - 1))

    if row < 0:
        return 0
        
    line = lines[int(row)]
    col = 0
    closest_dist = float('inf')
    
    for i in range(len(line) + 1):
        sub_text = line[:i]
        width = font.get_rect(sub_text).width
        dist = abs(width - doc_x)
        
        if dist < closest_dist:
            closest_dist = dist
            col = i
        else:
            break
            
    current_char_count = 0
    for i in range(row):
        current_char_count += len(lines[i]) + 1
        
    return current_char_count + col

def detectkey(events, text, cursor_index, selection_start, undo_stack, screen, scroll_x, scroll_y, font, scale, is_dragging, top_offset=0):
    openCV = False
    
    for event in events:
        mods = pygame.key.get_mods()
        shift_hold = mods & pygame.KMOD_SHIFT
        cmd_held = mods & pygame.KMOD_META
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
                elif cursor_index > 0:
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
                if shift_hold and selection_start is None: selection_start = cursor_index
                elif not shift_hold: selection_start = None
                cursor_index = word_left(text, cursor_index) if option_held else max(0, cursor_index - 1)

            elif event.key == pygame.K_RIGHT:
                if shift_hold and selection_start is None: selection_start = cursor_index
                elif not shift_hold: selection_start = None
                cursor_index = word_right(text, cursor_index) if option_held else min(len(text), cursor_index + 1)

            elif event.key == pygame.K_UP:
                if shift_hold and selection_start is None: selection_start = cursor_index
                elif not shift_hold: selection_start = None
                cursor_index = move_vertical(text, cursor_index, -1)

            elif event.key == pygame.K_DOWN:
                if shift_hold and selection_start is None: selection_start = cursor_index
                elif not shift_hold: selection_start = None
                cursor_index = move_vertical(text, cursor_index, 1)

            elif event.key == pygame.K_TAB:
                undo(undo_stack, text, cursor_index, selection_start)  
                text = text[:cursor_index] + "  " + text[cursor_index:]
                cursor_index += 2

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                clicked_index = mouse_click(event.pos, text, font, scroll_x, scroll_y, scale, top_offset)
                if shift_hold:
                    if selection_start is None: selection_start = cursor_index
                    cursor_index = clicked_index
                else:
                    cursor_index = clicked_index
                    selection_start = cursor_index
                    is_dragging = True

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                is_dragging = False
                if selection_start == cursor_index:
                    selection_start = None

    if is_dragging:
        mouse_pos = pygame.mouse.get_pos()
        cursor_index = mouse_click(mouse_pos, text, font, scroll_x, scroll_y, scale, top_offset)

    return text, cursor_index, selection_start, undo_stack, openCV, is_dragging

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
        if current_count <= cursor_index <= current_count + len(line):
            row, col = i, cursor_index - current_count
            break
        current_count += len(line) + 1

    target_row = row + direction
    if 0 <= target_row < len(lines):
        target_col = min(col, len(lines[target_row]))
        return sum(len(lines[r]) + 1 for r in range(target_row)) + target_col
    return cursor_index

def auto_indent(text, cursor_index):
    lines = text[:cursor_index].split("\n")
    if not lines: return ""
    last_line = lines[-1]
    indent = " " * (len(last_line) - len(last_line.lstrip("  ")))
    if last_line.strip().endswith(":"): indent += "  "
    return indent

def word_left(text, cursor_index):
    if cursor_index == 0: return 0
    while cursor_index > 0 and text[cursor_index - 1].isspace(): cursor_index -= 1
    while cursor_index > 0 and not text[cursor_index - 1].isspace(): cursor_index -= 1
    return cursor_index

def word_right(text, cursor_index):
    while cursor_index < len(text) and not text[cursor_index].isspace(): cursor_index += 1
    while cursor_index < len(text) and text[cursor_index].isspace(): cursor_index += 1
    return cursor_index