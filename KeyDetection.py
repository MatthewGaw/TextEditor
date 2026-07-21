import pygame

def detectkey(events, text, cursor_index, screen):
    openCV = False
    
    for event in events:
        if event.type == pygame.TEXTINPUT:
            text = text[:cursor_index] + event.text + text[cursor_index:]
            cursor_index += len(event.text)
        
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                openCV = True

            elif event.key == pygame.K_BACKSPACE:
                if cursor_index > 0:
                    text = text[:cursor_index - 1] + text[cursor_index:]
                    cursor_index -= 1
                
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                text = text[:cursor_index] + "\n" + text[cursor_index:]
                cursor_index += 1

            elif event.key == pygame.K_LEFT:
                cursor_index = max(0, cursor_index - 1)

            elif event.key == pygame.K_RIGHT:
                cursor_index = min(len(text), cursor_index + 1)

            elif event.key == pygame.K_UP:
                cursor_index = move_vertical(text, cursor_index, -1)

            elif event.key == pygame.K_DOWN:
                cursor_index = move_vertical(text, cursor_index, 1)

            elif event.key == pygame.K_TAB:
                text += "  "
                cursor_index = len(text)

    return text, cursor_index, openCV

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