import pygame 
import pygame.freetype
from pygame._sdl2.video import Window
from Letters import Characters
from KeyDetection import detectkey
from ComandVeiw import CommandLine
from Constants import *
from TokeniseLogic import tokenize_text

pygame.init()
pygame.freetype.init()

logicsize = SCREEN_SIZE

window = Window("Text Editor", size = logicsize, allow_high_dpi = True)
screen = window.get_surface()

scale = screen.get_width() / logicsize[0]

clock = pygame.time.Clock()
running = True

pygame.key.set_repeat(500, 50)

text = "" 
cursor_index = 0
selection_start = None

undostack = []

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

    text, cursor_index, selection_start, undo_stack, openCV = detectkey(events, text, cursor_index, selection_start, undostack, screen)

    if text != last_tokenized_text:
        cached_tokens = tokenize_text(text)
        last_tokenized_text = text

    if openCV:
        text = CV.open(screen, clock, text, window)
        cursor_index = len(text)
        selection_start = None

    screen.fill(MAIN_BACKGROUND)
    
    char = Characters(text, cursor_index, selection_start, cached_tokens)
    char.draw(screen, mainfont)

    window.flip()
    clock.tick(60)

pygame.quit()