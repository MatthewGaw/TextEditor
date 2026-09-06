import pygame
from Constants import MAIN_FONT_WHITE, CMD_GREY, PANEL_BACKGROUND, BORDER_COLOR, STATUS_BAR_BACKGROUND


TAB_BAR_BASE_HEIGHT = 34
TAB_MIN_WIDTH = 90
TAB_MAX_WIDTH = 180
TAB_PADDING_X = 14
TAB_GAP = 4
NEW_TAB_SIZE = 20


class Tab:
    next_id = 1

    def __init__(self, text="", file_name=None, file_path=None):
        self.id = Tab.next_id
        Tab.next_id += 1

        self.text = text
        self.cursor_index = 0
        self.selection_start = None
        self.undo_stack = []
        self.is_dragging = False

        self.scroll_x = 0
        self.scroll_y = 0

        self.cached_tokens = []
        self.last_tokenized_text = None

        self.file_name = file_name
        self.file_path = file_path
        self.dirty = False
        self.has_been_saved = file_name is not None

    @property
    def label(self):
        return self.file_name if self.file_name else "untitled"


class TabBar:
    def __init__(self, font, scale=1.0):
        self.font = font
        self.scale = scale
        self._tab_rects = []
        self._new_tab_rect = None

    def height(self):
        return int(TAB_BAR_BASE_HEIGHT * self.scale)

    def handle_click(self, pos, tabs, active_index):
        x, y = pos

        for rect, close_rect, idx in self._tab_rects:
            if close_rect.collidepoint(x, y):
                return active_index, idx, False
            if rect.collidepoint(x, y):
                return idx, None, False

        if self._new_tab_rect and self._new_tab_rect.collidepoint(x, y):
            return active_index, None, True

        return active_index, None, False

    def draw(self, screen, tabs, active_index):
        scale = self.scale
        bar_height = self.height()
        width = screen.get_width()

        bar_rect = pygame.Rect(0, 0, width, bar_height)
        pygame.draw.rect(screen, STATUS_BAR_BACKGROUND, bar_rect)
        pygame.draw.line(screen, BORDER_COLOR, (0, bar_height), (width, bar_height), 1)

        pad_x = int(TAB_PADDING_X * scale)
        gap = int(TAB_GAP * scale)
        top_pad = int(4 * scale)
        tab_height = bar_height - top_pad
        radius = int(6 * scale)
        line_height = self.font.get_sized_height()

        self._tab_rects = []
        x = int(8 * scale)

        for idx, tab in enumerate(tabs):
            label = ("\u25cf " if tab.dirty else "") + tab.label
            is_active = idx == active_index
            colour = MAIN_FONT_WHITE if is_active else CMD_GREY

            full_rect_probe = self.font.get_rect(label)
            tab_width = min(
                max(full_rect_probe.width + pad_x * 2 + int(20 * scale), int(TAB_MIN_WIDTH * scale)),
                int(TAB_MAX_WIDTH * scale),
            )

            tab_rect = pygame.Rect(x, top_pad, tab_width, tab_height)

            if is_active:
                pygame.draw.rect(screen, PANEL_BACKGROUND, tab_rect, border_radius=radius)
                pygame.draw.rect(screen, BORDER_COLOR, tab_rect, width=1, border_radius=radius)
                pygame.draw.line(
                    screen, PANEL_BACKGROUND,
                    (tab_rect.x + 2, bar_height), (tab_rect.right - 2, bar_height), 2,
                )

            close_size = int(14 * scale)
            close_rect = pygame.Rect(
                tab_rect.right - close_size - int(8 * scale),
                tab_rect.y + (tab_rect.height - close_size) // 2,
                close_size, close_size,
            )

            max_text_width = close_rect.x - tab_rect.x - pad_x
            clipped_label = label
            while self.font.get_rect(clipped_label).width > max_text_width and len(clipped_label) > 1:
                clipped_label = clipped_label[:-1]
            if clipped_label != label and len(clipped_label) > 1:
                clipped_label = clipped_label[:-1] + "\u2026"

            text_surface, _ = self.font.render(clipped_label, colour)
            text_y = tab_rect.y + (tab_rect.height - line_height) // 2
            screen.blit(text_surface, (tab_rect.x + pad_x, text_y))

            cx, cy = close_rect.center
            offset = int(4 * scale)
            pygame.draw.line(screen, colour, (cx - offset, cy - offset), (cx + offset, cy + offset), 1)
            pygame.draw.line(screen, colour, (cx - offset, cy + offset), (cx + offset, cy - offset), 1)

            self._tab_rects.append((tab_rect, close_rect, idx))
            x = tab_rect.right + gap

        new_tab_size = int(NEW_TAB_SIZE * scale)
        new_tab_rect = pygame.Rect(
            x, top_pad + (tab_height - new_tab_size) // 2, new_tab_size, new_tab_size
        )
        pygame.draw.rect(screen, PANEL_BACKGROUND, new_tab_rect, border_radius=int(4 * scale))
        pygame.draw.rect(screen, BORDER_COLOR, new_tab_rect, width=1, border_radius=int(4 * scale))

        px, py = new_tab_rect.center
        plus_len = int(5 * scale)
        pygame.draw.line(screen, CMD_GREY, (px - plus_len, py), (px + plus_len, py), 1)
        pygame.draw.line(screen, CMD_GREY, (px, py - plus_len), (px, py + plus_len), 1)

        self._new_tab_rect = new_tab_rect
