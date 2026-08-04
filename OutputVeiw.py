import pygame
from Constants import MAIN_BACKGROUND, MAIN_FONT_WHITE, CMD_GREY, PANEL_BACKGROUND, BORDER_COLOR


class OutputView:
    def __init__(self, font, scale=1.0):
        self.font = font
        self.scale = scale

    def open(self, screen, clock, output_text, window):
        active = True
        scroll_offset = 0

        lines = output_text.split("\n") if output_text else ["(no output)"]

        line_height = self.font.get_sized_height()
        start_x = int(16 * self.scale)

        header_height = line_height + int(16 * self.scale)
        content_start_y = header_height + int(10 * self.scale)

        while active:
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                elif event.type == pygame.WINDOWRESIZED:
                    screen = window.get_surface()

                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER):
                        active = False
                    elif event.key == pygame.K_UP:
                        scroll_offset = max(0, scroll_offset - 1)
                    elif event.key == pygame.K_DOWN:
                        scroll_offset = min(max(0, len(lines) - 1), scroll_offset + 1)

            screen.fill(MAIN_BACKGROUND)

            header_rect = pygame.Rect(0, 0, screen.get_width(), header_height)
            pygame.draw.rect(screen, PANEL_BACKGROUND, header_rect)
            pygame.draw.line(screen, BORDER_COLOR, (0, header_height), (screen.get_width(), header_height), 1)

            header_surface, _ = self.font.render(
                "Output   \u00b7   Esc/Enter to close   \u00b7   Up/Down to scroll", CMD_GREY
            )
            header_y = header_rect.y + (header_height - line_height) // 2
            screen.blit(header_surface, (start_x, header_y))

            visible_lines = lines[scroll_offset:]
            for i, line in enumerate(visible_lines):
                y = content_start_y + i * line_height
                if y + line_height > screen.get_height():
                    break
                if line:
                    line_surface, _ = self.font.render(line, MAIN_FONT_WHITE)
                    screen.blit(line_surface, (start_x, y))

            window.flip()
            clock.tick(60)
