import pygame
from Constants import MAIN_FONT_WHITE, SELECTION_COLOR

class Characters:
    def __init__(self, text, cursor_index, selection_start, scale = 1.0):
        self.text = text
        self.cursor_index = cursor_index
        self.selection_start = selection_start
        self.scale = scale

    def draw(self, screen, font):
        line_height = font.get_sized_height()
        lines = self.text.split("\n")
        
        line_num_x = int(10 * self.scale)   
        text_x = int(45 * self.scale)
        start_y = int(25 * self.scale)
        
        show_cursor = (pygame.time.get_ticks() // 500) % 2 == 0

        sel_start = sel_end = None
        if self.selection_start is not None and self.selection_start != self.cursor_index:
            sel_start, sel_end = sorted((self.selection_start, self.cursor_index))
        
        current_char_count = 0
        cursor_pos = None

        for i, line in enumerate(lines):
            current_y = start_y + (i * line_height)

            line_start = current_char_count
            line_end = current_char_count + len(line)

            if sel_start is not None and line_end >= sel_start and line_start <= sel_end:
                local_start = max(sel_start, line_start) - line_start
                local_end = min(sel_end, line_end) - line_start
                pre_width = font.get_rect(line[:local_start]).width if local_start else 0
                sel_width = font.get_rect(line[local_start:local_end]).width if local_end > local_start else 0 
                if sel_width > 0:
                    highlight_rect = pygame.Rect(text_x + pre_width, current_y, sel_width, line_height)
                    pygame.draw.rect(screen, SELECTION_COLOR, highlight_rect)
            
            linenum = str(i + 1)
            linenumber_surface, _ = font.render(linenum, (169, 169, 169))
            screen.blit(linenumber_surface, (line_num_x, current_y))

            text_surface, _ = font.render(line, (255, 255, 255))
            screen.blit(text_surface, (text_x, current_y))

            line_length = len(line)
            if current_char_count <= self.cursor_index <= current_char_count + line_length:
                col_index = self.cursor_index - current_char_count
                sub_text = line[:col_index]
                cx = text_x + font.get_rect(sub_text).width
                cy = current_y
                cursor_pos = (cx, cy)

            current_char_count += line_length + 1

        if show_cursor and cursor_pos:
            cx, cy = cursor_pos
            pygame.draw.line(screen, (255, 255, 255), (cx, cy), (cx, cy + line_height), 3)