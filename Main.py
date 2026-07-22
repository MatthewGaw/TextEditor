import pygame 
import pygame.freetype
from pygame._sdl2.video import Window
from Letters import Characters
from KeyDetection import detectkey
from ComandVeiw import CommandLine
from Constants import *

pygame.init()
pygame.freetype.init()

logicsize = SCREEN_SIZE

window = Window("Text Editor", size = logicsize, allow_high_dpi = True)
screen = window.get_surface()

scale = screen.get_width() / logicsize[0]

clock = pygame.time.Clock()
running = True

text = "" 
cursor_index = 0
mainfont = pygame.freetype.SysFont("menlo", int(MAIN_FONT_SIZE * scale))
mainfont.antialiased = True
mainfont.pad = True

CV = CommandLine(mainfont, scale)

while running:
    events = pygame.event.get()
    
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    text, cursor_index, openCV = detectkey(events, text, cursor_index, screen)

    if openCV:
        text = CV.open(screen, clock, text, window)
        cursor_index = len(text)

    screen.fill(MAIN_BACKGROUND)
    
    char = Characters(text, cursor_index)
    char.draw(screen, mainfont)

    window.flip()
    clock.tick(60)

pygame.quit()

print(pygame.version.ver)
print(logicsize, screen.get_size())