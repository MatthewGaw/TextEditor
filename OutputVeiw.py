import pygame
from Constants import MAIN_BACKGROUND, MAIN_FONT_WHITE, CMD_GREY


class OutputView:
    def __init__(self, font, scale=1.0):
        self.font = font
        self.scale = scale

    def open(self, screen, clock, output_text, window):
        active = True
        scroll_offset = 0

        lines = output_text.split("\n") if output_text else ["(no output)"]

        line_height = self.font.get_sized_height()
        start_x = int(10 * self.scale)
        start_y = int(25 * self.scale)
        header_y = int(5 * self.scale)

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

            header_surface, _ = self.font.render("Output  (ESC/Enter to close and Up/Down Arrows to scroll)", CMD_GREY)
            screen.blit(header_surface, (start_x, header_y))

            visible_lines = lines[scroll_offset:]
            for i, line in enumerate(visible_lines):
                y = start_y + i * line_height
                if y + line_height > screen.get_height():
                    break
                if line:
                    line_surface, _ = self.font.render(line, MAIN_FONT_WHITE)
                    screen.blit(line_surface, (start_x, y))

            window.flip()
            clock.tick(60)
