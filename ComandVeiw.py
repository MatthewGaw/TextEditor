import os
import pygame
from Runner import run_code
from Constants import *

class CommandLine:
    def __init__(self, font, scale = 1.0):
        self.font = font
        self.scale = scale

    def open(self, screen, clock, editor_text, window):
        cmd_text = ""
        cursor_index = 0
        active = True

        state = "COMMAND"
        action = ""
        file_name = ""

        while active:
            events = pygame.event.get()
            
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit

                if event.type == pygame.TEXTINPUT:
                    cmd_text = cmd_text[:cursor_index] + event.text + cmd_text[cursor_index:]
                    cursor_index += len(event.text)

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        active = False

                    elif event.key == pygame.K_BACKSPACE:
                        if cursor_index > 0:
                            cmd_text = cmd_text[:cursor_index - 1] + cmd_text[cursor_index:]
                            cursor_index -= 1

                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        user_input = cmd_text.strip()

                        if state == "COMMAND":
                            if user_input == "run":
                                run_code(editor_text)
                                active = False 
                            elif user_input in ("save", "open"):
                                action = user_input
                                state = "GET_FILENAME"

                        elif state == "GET_FILENAME":
                            if user_input:
                                if not user_input.endswith(".py"):
                                    user_input += ".py"
                                file_name = user_input
                                state = "GET_PATH"

                        elif state == "GET_PATH":
                            file_path = user_input if user_input else "."
                            full_path = os.path.join(file_path, file_name)

                            if action == "save":
                                try:
                                    if file_path != "." and not os.path.exists(file_path):
                                        os.makedirs(file_path)

                                    with open(full_path, "w", encoding="utf-8") as f:
                                        f.write(editor_text)
                                    
                                    print(f"File saved successfully to: {full_path}")
                                except Exception as e:
                                    print(f"Error saving file: {e}")

                            elif action == "open":
                                try:
                                    with open(full_path, "r", encoding="utf-8") as f:
                                        editor_text = f.read()
                                    print(f"File opened successfully from: {full_path}")
                                except Exception as e:
                                    print(f"Error opening file: {e}")

                            active = False  

                        cmd_text = ""
                        cursor_index = 0

                    elif event.key == pygame.K_LEFT:
                        cursor_index = max(0, cursor_index - 1)

                    elif event.key == pygame.K_RIGHT:
                        cursor_index = min(len(cmd_text), cursor_index + 1)

            screen.fill(MAIN_BACKGROUND)

            if state == "COMMAND":
                prompt = "> "
            elif state == "GET_FILENAME":
                prompt = "File Name: "
            elif state == "GET_PATH":
                prompt = "Path (starts at parent directory): "

            prompt_surface, prompt_rect = self.font.render(prompt, CMD_GREY)
            cmd_surface, cmd_rect= self.font.render(cmd_text, MAIN_FONT_WHITE)

            prompt_x = int(10 * self.scale)
            cmd_x = prompt_x + prompt_surface.get_width()
            y_pos = int(25 * self.scale)

            screen.blit(prompt_surface, (prompt_x, y_pos))
            screen.blit(cmd_surface, (cmd_x, y_pos))

            if (pygame.time.get_ticks() // 500) % 2 == 0:
                sub_text = cmd_text[:cursor_index]
                cx = cmd_x + self.font.get_rect(sub_text).width
                line_height = self.font.get_sized_height()
                pygame.draw.line(screen, MAIN_FONT_WHITE, (cx, y_pos), (cx, y_pos + line_height), 2)

            window.flip()
            clock.tick(60)

        return editor_text