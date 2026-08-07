import pygame 
import pygame.freetype
from pygame._sdl2.video import Window
from Letters import Characters
from KeyDetection import detectkey
from ComandVeiw import CommandLine
from Constants import *
from TokeniseLogic import tokenize_text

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

text = "" 
cursor_index = 0
selection_start = None
is_dragging = False

undostack = []

scroll_x = 0
scroll_y = 0

mainfont = pygame.freetype.SysFont("menlo", int(MAIN_FONT_SIZE * scale))
mainfont.antialiased = True
mainfont.pad = True

CV = CommandLine(mainfont, scale)

cached_tokens = []
last_tokenized_text = None

while running:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.WINDOWRESIZED:
            screen = window.get_surface()

    text, cursor_index, selection_start, undo_stack, openCV, is_dragging = detectkey(
        events, text, cursor_index, selection_start, undostack, screen, 
        scroll_x, scroll_y, mainfont, scale, is_dragging
    )

    if text != last_tokenized_text:
        cached_tokens = tokenize_text(text)
        last_tokenized_text = text

    if openCV:
        text = CV.open(screen, clock, text, window)
        cursor_index = len(text)
        selection_start = None

    screen.fill(MAIN_BACKGROUND)
    
    char = Characters(text, cursor_index, selection_start, cached_tokens, scale, scroll_x, scroll_y)
    char.draw(screen, mainfont)
    scroll_x, scroll_y = char.scroll_x, char.scroll_y

    window.flip()
    clock.tick(60)

pygame.quit()