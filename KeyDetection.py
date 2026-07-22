import pygame
import pyperclip

def detectkey(events, text, cursor_index, selection_start, screen):
    openCV = False
    
    for event in events:
        mods = pygame.key.get_mods()
        shift_hold = mods & pygame.KMOD_SHIFT
        cmd_held = mods & pygame.KMOD_META #FOR WINDOWS/LINUX USERS: cange to KMOD_CTRL for it to work

        if event.type == pygame.TEXTINPUT:
            if selection_start is not None:
                    text, cursor_index = _delete_selection(text, cursor_index, selection_start)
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
                    start, end = sorted((selection_start, cursor_index))
                    pyperclip.copy(text[start:end])
                    cursor_index = start
                    selection_start = None

            elif cmd_held and event.key == pygame.K_v:
                if selection_start is not None:
                    text, cursor_index = _delete_selection(text, cursor_index, selection_start)
                    selection_start = None 
                pasted = pyperclip.paste()
                text = text[:cursor_index] + pasted + text[cursor_index:]
                cursor_index += len(pasted)

            elif cmd_held and event.key == pygame.K_a:
                selection_start = 0
                cursor_index = len(text)

            elif event.key == pygame.K_BACKSPACE:
                if selection_start is not None:
                    text, cursor_index = _delete_selection(text, cursor_index, selection_start)
                    selection_start = None
                if cursor_index > 0:
                    text = text[:cursor_index - 1] + text[cursor_index:]
                    cursor_index -= 1
                
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if selection_start is not None:
                    text, cursor_index = _delete_selection(text, cursor_index, selection_start)
                    selection_start = None
                text = text[:cursor_index] + "\n" + text[cursor_index:]
                cursor_index += 1

            elif event.key == pygame.K_LEFT:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                cursor_index = max(0, cursor_index - 1)

            elif event.key == pygame.K_RIGHT:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                cursor_index = min(len(text), cursor_index + 1)

            elif event.key == pygame.K_UP:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                cursor_index = move_vertical(text, cursor_index, -1)

            elif event.key == pygame.K_DOWN:
                if shift_hold and selection_start is None:
                    selection_start = cursor_index
                elif not shift_hold:
                    selection_start = None
                cursor_index = move_vertical(text, cursor_index, 1)

            elif event.key == pygame.K_TAB:
                text += "  "
                cursor_index = len(text)

    return text, cursor_index, selection_start, openCV

def _delete_selection(text, cursor_index, selection_start):
    start, end = sorted((selection_start, cursor_index))
    return text[:start] + text[end:], start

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