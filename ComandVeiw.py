import os
import subprocess
import sys
import pygame
from Runner import run_code
from OutputVeiw import OutputView
from Constants import *

CONSTANTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Constants.py")
TOKEN_TYPE_NAMES = ("STRING", "COMMENT", "NUMBER", "OP")

COMMAND_HINT = "run   save   save as   open   settings   help"

PROMPTS = {
    "COMMAND": "> ",
    "GET_FILENAME": "File Name: ",
    "GET_PATH": "Path (starts at parent directory): ",
    "SETTINGS_NAME": "Setting Name: ",
}


class CommandLine:
    def __init__(self, font, scale=1.0):
        self.font = font
        self.scale = scale
        self.output_view = OutputView(font, scale)

    def open(self, screen, clock, editor_text, window, tab=None,
              initial_state="COMMAND", initial_action=""):
        cmd_text = ""
        cursor_index = 0
        active = True

        state = initial_state
        action = initial_action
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
                            elif user_input == "save":
                                if self.quick_save(editor_text, tab):
                                    active = False
                                else:
                                    action = "save"
                                    state = "GET_FILENAME"

                            elif user_input == "save as":
                                action = "save"
                                state = "GET_FILENAME"

                            elif user_input == "open":
                                action = user_input
                                full_path = self.choose_open_path()
                                if full_path:
                                    opened_text = self.open_from_path(full_path, tab)
                                    if opened_text is not None:
                                        editor_text = opened_text
                                    active = False
                                else:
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

                                if action == "save":
                                    full_path = self.choose_save_path(file_name)
                                    if full_path:
                                        self.save_to_path(full_path, editor_text, tab)
                                        active = False
                                    else:
                                        state = "GET_PATH"
                                else:
                                    state = "GET_PATH"

                        elif state == "GET_PATH":
                            file_path = user_input if user_input else "."
                            full_path = os.path.join(file_path, file_name)

                            if action == "save":
                                self.save_to_path(full_path, editor_text, tab)

                            elif action == "open":
                                try:
                                    with open(full_path, "r", encoding="utf-8") as f:
                                        editor_text = f.read()

                                    if tab is not None:
                                        tab.file_name = file_name
                                        tab.file_path = file_path
                                        tab.dirty = False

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
                self.draw_help_panel(screen)
            else:
                prompt = PROMPTS.get(state, "> ")
                if state == "SETTINGS_VALUE":
                    prompt = f"New value for {setting_name}: "
                self.draw_command_bar(screen, state, prompt, cmd_text, cursor_index)

            window.flip()
            clock.tick(60)

        # Discard any buffered key-repeat events (e.g. a held Enter key that
        # triggered the save/open above) so they don't leak into the main
        # editor loop and get inserted as text once this dialog closes.
        pygame.event.clear(eventtype=[pygame.KEYDOWN, pygame.TEXTINPUT])

        return editor_text

    def draw_command_bar(self, screen, state, prompt, cmd_text, cursor_index):
        scale = self.scale
        line_height = self.font.get_sized_height()

        margin_x = int(20 * scale)
        padding_x = int(14 * scale)
        padding_y = int(10 * scale)
        top_y = int(16 * scale)
        radius = int(8 * scale)

        bar_rect = pygame.Rect(
            margin_x, top_y,
            screen.get_width() - 2 * margin_x,
            line_height + 2 * padding_y,
        )

        pygame.draw.rect(screen, PANEL_BACKGROUND, bar_rect, border_radius=radius)
        pygame.draw.rect(screen, BORDER_COLOR, bar_rect, width=1, border_radius=radius)

        prompt_surface, _ = self.font.render(prompt, CMD_GREY)
        cmd_surface, _ = self.font.render(cmd_text, MAIN_FONT_WHITE)

        text_y = bar_rect.y + (bar_rect.height - line_height) // 2
        prompt_x = bar_rect.x + padding_x
        cmd_x = prompt_x + prompt_surface.get_width()

        screen.blit(prompt_surface, (prompt_x, text_y))
        screen.blit(cmd_surface, (cmd_x, text_y))

        if (pygame.time.get_ticks() // 500) % 2 == 0:
            sub_text = cmd_text[:cursor_index]
            cx = cmd_x + self.font.get_rect(sub_text).width
            pygame.draw.line(screen, MAIN_FONT_WHITE, (cx, text_y), (cx, text_y + line_height), 2)

        if state == "COMMAND":
            hint_surface, _ = self.font.render(COMMAND_HINT, CMD_GREY)
            hint_y = bar_rect.bottom + int(8 * scale)
            screen.blit(hint_surface, (bar_rect.x + padding_x, hint_y))

    def draw_help_panel(self, screen):
        scale = self.scale

        try:
            with open("Help.txt", "r") as f:
                help_text = f.read()
        except OSError:
            help_text = "Help.txt not found."

        help_lines = help_text.split("\n")
        line_height = self.font.get_sized_height()

        margin_x = int(20 * scale)
        margin_y = int(16 * scale)
        padding_x = int(16 * scale)
        padding_y = int(14 * scale)
        radius = int(8 * scale)

        content_height = len(help_lines) * line_height
        panel_rect = pygame.Rect(
            margin_x, margin_y,
            screen.get_width() - 2 * margin_x,
            min(content_height + padding_y * 3 + line_height, screen.get_height() - 2 * margin_y),
        )

        pygame.draw.rect(screen, PANEL_BACKGROUND, panel_rect, border_radius=radius)
        pygame.draw.rect(screen, BORDER_COLOR, panel_rect, width=1, border_radius=radius)

        title_surface, _ = self.font.render("Help", MAIN_FONT_WHITE)
        title_y = panel_rect.y + padding_y
        screen.blit(title_surface, (panel_rect.x + padding_x, title_y))

        sep_y = title_y + line_height + int(6 * scale)
        pygame.draw.line(
            screen, BORDER_COLOR,
            (panel_rect.x + padding_x, sep_y),
            (panel_rect.right - padding_x, sep_y),
            1,
        )

        start_x = panel_rect.x + padding_x
        start_y = sep_y + int(10 * scale)
        bottom_limit = panel_rect.bottom - padding_y

        for i, line in enumerate(help_lines):
            y = start_y + i * line_height
            if y + line_height > bottom_limit:
                break
            if line:
                line_surface, _ = self.font.render(line, CMD_GREY)
                screen.blit(line_surface, (start_x, y))

    def choose_save_path(self, default_name):
        if sys.platform != "darwin":
            return None

        script = (
            f'POSIX path of (choose file name with prompt "Save File" '
            f'default name "{default_name}")'
        )
        try:
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True, text=True, timeout=120,
            )
        except Exception:
            return None

        if result.returncode != 0:
            return None

        path = result.stdout.strip()
        return path if path else None

    def choose_open_path(self):
        if sys.platform != "darwin":
            return None

        script = 'POSIX path of (choose file with prompt "Open File")'
        try:
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True, text=True, timeout=120,
            )
        except Exception:
            return None

        if result.returncode != 0:
            return None

        path = result.stdout.strip()
        return path if path else None

    def open_from_path(self, full_path, tab):
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                text = f.read()

            if tab is not None:
                tab.file_name = os.path.basename(full_path)
                tab.file_path = os.path.dirname(full_path)
                tab.dirty = False

            print(f"File opened successfully from: {full_path}")
            return text
        except Exception as e:
            print(f"Error opening file: {e}")
            return None

    def quick_save(self, editor_text, tab):
        if tab is None or not tab.has_been_saved or not tab.file_name:
            return False

        full_path = os.path.join(tab.file_path, tab.file_name)
        self.save_to_path(full_path, editor_text, tab)
        return True

    def save_to_path(self, full_path, editor_text, tab):
        try:
            dir_path = os.path.dirname(full_path)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path)

            with open(full_path, "w", encoding="utf-8") as f:
                f.write(editor_text)

            if tab is not None:
                tab.file_name = os.path.basename(full_path)
                tab.file_path = os.path.dirname(full_path)
                tab.dirty = False
                tab.has_been_saved = True

            print(f"File saved successfully to: {full_path}")
        except Exception as e:
            print(f"Error saving file: {e}")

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
