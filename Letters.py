import pygame
from Constants import MAIN_FONT_WHITE, SELECTION_COLOR, CMD_GREY, STATUS_BAR_BACKGROUND, BORDER_COLOR

class Characters:
    def __init__(self, text, cursor_index, selection_start, tokens=None, scale=1.0, scroll_x=0, scroll_y=0, top_offset=0):
        self.text = text
        self.cursor_index = cursor_index
        self.selection_start = selection_start
        self.tokens = tokens or []
        self.scale = scale
        self.scroll_x = scroll_x
        self.scroll_y = scroll_y
        self.top_offset = top_offset

    def draw(self, screen, font):
        line_height = font.get_sized_height()
        lines = self.text.split("\n")

        gutter_x = int(10 * self.scale)
        text_x = int(45 * self.scale)
        start_y = int(25 * self.scale) + self.top_offset

        status_bar_height = int(24 * self.scale)

        viewport_w = screen.get_width()
        viewport_h = screen.get_height() - status_bar_height

        show_cursor = (pygame.time.get_ticks() // 500) % 2 == 0

        sel_start = sel_end = None
        if self.selection_start is not None and self.selection_start != self.cursor_index:
            sel_start, sel_end = sorted((self.selection_start, self.cursor_index))

        current_char_count = 0
        cursor_row = 0
        cursor_col = 0
        for i, line in enumerate(lines):
            line_length = len(line)
            if current_char_count <= self.cursor_index <= current_char_count + line_length:
                cursor_row = i
                cursor_col = self.cursor_index - current_char_count
                break
            current_char_count += line_length + 1

        cursor_y_doc = start_y + cursor_row * line_height
        cursor_x_doc = text_x + font.get_rect(lines[cursor_row][:cursor_col]).width

        if cursor_y_doc - self.scroll_y < start_y:
            self.scroll_y = cursor_y_doc - start_y
        elif cursor_y_doc - self.scroll_y + line_height > viewport_h:
            self.scroll_y = cursor_y_doc + line_height - viewport_h

        cursor_margin = int(10 * self.scale)
        if cursor_x_doc - self.scroll_x < text_x:
            self.scroll_x = cursor_x_doc - text_x
        elif cursor_x_doc - self.scroll_x + cursor_margin > viewport_w:
            self.scroll_x = cursor_x_doc + cursor_margin - viewport_w

        self.scroll_x = max(0, self.scroll_x)
        self.scroll_y = max(0, self.scroll_y)

        text_area = pygame.Rect(text_x, start_y, max(0, viewport_w - text_x), max(0, viewport_h - start_y))
        screen.set_clip(text_area)

        current_char_count = 0
        cursor_pos = None

        for i, line in enumerate(lines):
            doc_y = start_y + i * line_height
            screen_y = doc_y - self.scroll_y

            line_start = current_char_count
            line_end = current_char_count + len(line)
            line_length = len(line)

            if screen_y + line_height < start_y or screen_y > viewport_h:
                current_char_count += line_length + 1
                continue

            if sel_start is not None and line_end >= sel_start and line_start <= sel_end:
                local_start = max(sel_start, line_start) - line_start
                local_end = min(sel_end, line_end) - line_start
                pre_width = font.get_rect(line[:local_start]).width if local_start else 0
                sel_width = font.get_rect(line[local_start:local_end]).width if local_end > local_start else 0
                if sel_width > 0:
                    highlight_rect = pygame.Rect(text_x + pre_width - self.scroll_x, screen_y, sel_width, line_height)
                    pygame.draw.rect(screen, SELECTION_COLOR, highlight_rect)

            self.DrawLineTokens(screen, font, line, line_start, text_x - self.scroll_x, screen_y)

            if current_char_count <= self.cursor_index <= current_char_count + line_length:
                col_index = self.cursor_index - current_char_count
                sub_text = line[:col_index]
                cx = text_x - self.scroll_x + font.get_rect(sub_text).width
                cursor_pos = (cx, screen_y)

            current_char_count += line_length + 1

        screen.set_clip(None)

        gutter_area = pygame.Rect(0, start_y, text_x, max(0, viewport_h - start_y))
        screen.set_clip(gutter_area)
        for i, line in enumerate(lines):
            doc_y = start_y + i * line_height
            screen_y = doc_y - self.scroll_y
            if screen_y + line_height < start_y or screen_y > viewport_h:
                continue
            linenum = str(i + 1)
            linenumber_surface, _ = font.render(linenum, (169, 169, 169))
            screen.blit(linenumber_surface, (gutter_x, screen_y))
        screen.set_clip(None)

        if show_cursor and cursor_pos:
            cx, cy = cursor_pos
            pygame.draw.line(screen, (255, 255, 255), (cx, cy), (cx, cy + line_height), 3)

        self.draw_status_bar(screen, font, cursor_row, cursor_col, status_bar_height)

    def draw_status_bar(self, screen, font, row, col, bar_height):
        line_height = font.get_sized_height()
        viewport_w = screen.get_width()
        viewport_h = screen.get_height()

        bar_rect = pygame.Rect(0, viewport_h - bar_height, viewport_w, bar_height)
        pygame.draw.rect(screen, STATUS_BAR_BACKGROUND, bar_rect)
        pygame.draw.line(screen, BORDER_COLOR, (0, bar_rect.y), (viewport_w, bar_rect.y), 1)

        pad_x = int(10 * self.scale)
        text_y = bar_rect.y + (bar_height - line_height) // 2

        left_surface, _ = font.render(f"Ln {row + 1}, Col {col + 1}", CMD_GREY)
        screen.blit(left_surface, (pad_x, text_y))

        right_surface, _ = font.render("Esc  Commands", CMD_GREY)
        right_x = viewport_w - right_surface.get_width() - pad_x
        screen.blit(right_surface, (right_x, text_y))

    def DrawLineTokens(self, screen, font, line, line_start, text_x, current_y):
        if not line:
            return

        colors = [MAIN_FONT_WHITE] * len(line)

        for start_flat, end_flat, color in self.tokens:
            seg_start = max(start_flat, line_start) - line_start
            seg_end = min(end_flat, line_start + len(line)) - line_start

            if seg_start < seg_end:
                for idx in range(max(seg_start, 0), min(seg_end, len(line))):
                    colors[idx] = color

        x_offset = 0
        run_start = 0

        for idx in range(1, len(line) + 1):
            if idx == len(line) or colors[idx] != colors[run_start]:
                segment = line[run_start:idx]
                surface, _ = font.render(segment, colors[run_start])
                screen.blit(surface, (text_x + x_offset, current_y))
                x_offset += font.get_rect(segment).width
                run_start = idx
