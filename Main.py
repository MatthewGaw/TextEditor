import pygame
import pygame.freetype
from pygame._sdl2.video import Window
from Letters import Characters
from KeyDetection import detectkey
from ComandVeiw import CommandLine
from Constants import *
from TokeniseLogic import tokenize_text
from Tabs import Tab, TabBar

pygame.display.init()
pygame.font.init()
pygame.freetype.init()

logicsize = SCREEN_SIZE

window = Window("Text Editor", size=logicsize, allow_high_dpi=True, resizable=True)
window.minimum_size = (200, 200)
screen = window.get_surface()

scale = screen.get_width() / window.size[0]

clock = pygame.time.Clock()
running = True

pygame.key.set_repeat(500, 50)

mainfont = pygame.freetype.SysFont("menlo", int(MAIN_FONT_SIZE * scale))
mainfont.antialiased = True
mainfont.pad = True

CV = CommandLine(mainfont, scale)
tab_bar = TabBar(mainfont, scale)

tabs = [Tab()]
active_index = 0


def close_tab(index):
    global tabs, active_index

    closed_was_active = index == active_index
    tabs.pop(index)

    if not tabs:
        tabs.append(Tab())
        active_index = 0
        return

    if index < active_index:
        active_index -= 1
    elif closed_was_active:
        active_index = min(index, len(tabs) - 1)


while running:
    events = pygame.event.get()
    tab_bar_height = tab_bar.height()
    forwarded_events = []

    for event in events:
        if event.type == pygame.QUIT:
            running = False
            forwarded_events.append(event)
            continue

        if event.type == pygame.WINDOWRESIZED:
            screen = window.get_surface()
            forwarded_events.append(event)
            continue

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and event.pos[1] * scale < tab_bar_height:
            click_pos = (event.pos[0] * scale, event.pos[1] * scale)
            new_active, close_index, new_tab_requested = tab_bar.handle_click(click_pos, tabs, active_index)

            if new_tab_requested:
                tabs.append(Tab())
                active_index = len(tabs) - 1
            elif close_index is not None:
                close_tab(close_index)
            else:
                active_index = new_active
            continue

        if event.type == pygame.KEYDOWN:
            mods = pygame.key.get_mods()
            cmd_held = mods & pygame.KMOD_META

            if cmd_held and event.key == pygame.K_t:
                tabs.append(Tab())
                active_index = len(tabs) - 1
                continue

            if cmd_held and event.key == pygame.K_e:
                close_tab(active_index)
                continue

            if cmd_held and pygame.K_1 <= event.key <= pygame.K_9:
                target = event.key - pygame.K_1
                if target < len(tabs):
                    active_index = target
                continue

            if cmd_held and event.key == pygame.K_s:
                save_tab = tabs[active_index]
                if not CV.quick_save(save_tab.text, save_tab):
                    save_tab.text = CV.open(
                        screen, clock, save_tab.text, window, tab=save_tab,
                        initial_state="GET_FILENAME", initial_action="save",
                    )
                    save_tab.cursor_index = len(save_tab.text)
                    save_tab.selection_start = None
                    save_tab.last_tokenized_text = None
                continue

        forwarded_events.append(event)

    active_tab = tabs[active_index]
    text_before = active_tab.text

    (
        active_tab.text,
        active_tab.cursor_index,
        active_tab.selection_start,
        active_tab.undo_stack,
        openCV,
        active_tab.is_dragging,
    ) = detectkey(
        forwarded_events, active_tab.text, active_tab.cursor_index, active_tab.selection_start,
        active_tab.undo_stack, screen, active_tab.scroll_x, active_tab.scroll_y, mainfont, scale,
        active_tab.is_dragging, top_offset=tab_bar_height,
    )

    if active_tab.text != text_before:
        active_tab.dirty = True

    if active_tab.text != active_tab.last_tokenized_text:
        active_tab.cached_tokens = tokenize_text(active_tab.text)
        active_tab.last_tokenized_text = active_tab.text

    if openCV:
        active_tab.text = CV.open(screen, clock, active_tab.text, window, tab=active_tab)
        active_tab.cursor_index = len(active_tab.text)
        active_tab.selection_start = None
        active_tab.last_tokenized_text = None

    screen.fill(MAIN_BACKGROUND)

    char = Characters(
        active_tab.text, active_tab.cursor_index, active_tab.selection_start,
        active_tab.cached_tokens, scale, active_tab.scroll_x, active_tab.scroll_y,
        top_offset=tab_bar_height,
    )
    char.draw(screen, mainfont)
    active_tab.scroll_x, active_tab.scroll_y = char.scroll_x, char.scroll_y

    tab_bar.draw(screen, tabs, active_index)

    window.flip()
    clock.tick(60)

pygame.quit()
