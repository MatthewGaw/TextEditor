import os
import pygame
from Runner import run_code
from OutputVeiw import OutputView
from Constants import *

CONSTANTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Constants.py")
TOKEN_TYPE_NAMES = ("STRING", "COMMENT", "NUMBER", "OP")

class CommandLine:
    def __init__(self, font, scale = 1.0):
        self.font = font
        self.scale = scale
        self.output_view = OutputView(font, scale)

    def open(self, screen, clock, editor_text, window):
        cmd_text = ""
        cursor_index = 0
        active = True

        state = "COMMAND"
        action = ""
        file_name = ""
        setting_name = ""

        while active:
            events = pygame.event.get()
            
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                elif event.type == pygame.WINDOWRESIZED:
                    screen = window.get_surface()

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
                                output = run_code(editor_text)
                                self.output_view.open(screen, clock, output, window)
                                active = False 
                            elif user_input == "settings":
                                state = "SETTINGS_NAME"
                            elif user_input == "help":
                                state = "HELP"
                            elif user_input in ("save", "open"):
                                action = user_input
                                state = "GET_FILENAME"

                        elif state == "SETTINGS_NAME":
                            setting_name = user_input
                            state = "SETTINGS_VALUE"

                        elif state == "SETTINGS_VALUE":
                            self.apply_setting_change(setting_name, user_input)
                            active = False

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

            if state == "HELP":
                with open("Help.txt", "r") as f:
                    help_text = f.read()

                help_lines = help_text.split("\n")
                line_height = self.font.get_sized_height()
                start_x = int(10 * self.scale)
                start_y = int(25 * self.scale)

                for i, line in enumerate(help_lines):
                    if line:
                        line_surface, _ = self.font.render(line, CMD_GREY)
                        screen.blit(line_surface, (start_x, start_y + i * line_height))

            else:
                if state == "COMMAND":
                    prompt = "> "
                elif state == "GET_FILENAME":
                    prompt = "File Name: "
                elif state == "GET_PATH":
                    prompt = "Path (starts at parent directory): "
                elif state == "SETTINGS_NAME":
                    prompt = "Setting Name: "
                elif state == "SETTINGS_VALUE":
                    prompt = f"New value for {setting_name}: "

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

    def apply_setting_change(self, setting_name, valueinput):
        try:
            value = valueinput
        except (ValueError, SyntaxError):
            value = valueinput

        with open(CONSTANTS_PATH, "r") as f:
            lines = f.readlines()

        found = False
        for i, line in enumerate(lines):
            if setting_name in TOKEN_TYPE_NAMES:
                if f"tokenize.{setting_name}:" in line:
                    lines[i] = f"    tokenize.{setting_name}: {value},\n"
                    found = True
                    break
            else:
                stripped = line.strip()
                if stripped.startswith(f"{setting_name} ") or stripped.startswith(f"{setting_name}="):
                    lines[i] = f"{setting_name} = {value}\n"
                    found = True
                    break

        if found:
            with open(CONSTANTS_PATH, "w") as f:
                f.writelines(lines)
            print(f"Updated {setting_name} to {value}. Restart the editor for it to take effect.")
        else:
            print(f"Setting '{setting_name}' not found in Constants.py.")