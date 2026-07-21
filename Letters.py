import pygame

class Characters:
    def __init__(self, text, cursor_index, scale = 1.0):
        self.text = text
        self.cursor_index = cursor_index
        self.scale = scale

    def draw(self, screen, font):
        line_height = font.get_sized_height()
        lines = self.text.split("\n")
        
        line_num_x = int(10 * self.scale)   
        text_x = int(45 * self.scale)
        start_y = int(25 * self.scale)
        
        show_cursor = (pygame.time.get_ticks() // 500) % 2 == 0
        
        current_char_count = 0
        cursor_pos = None

        for i, line in enumerate(lines):
            current_y = start_y + (i * line_height)
            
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