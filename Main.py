import pygame 
from Letters import Characters
from KeyDetection import detectkey
from ComandVeiw import CommandLine

pygame.init()
screen = pygame.display.set_mode((1024, 664))
clock = pygame.time.Clock()
running = True

text = "" 
cursor_index = 0
mainfont = pygame.font.SysFont("menlo", 20) 
pygame.display.set_caption("Text_Input")

CV = CommandLine(mainfont)

while running:
    events = pygame.event.get()
    
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    text, cursor_index, openCV = detectkey(events, text, cursor_index, screen)

    if openCV:
        text = CV.open(screen, clock, text)
        cursor_index = len(text)

    screen.fill((0, 0, 0))
    
    char = Characters(text, cursor_index)
    char.draw(screen, mainfont)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()