import sys

import pygame
pygame.init()
screen = pygame.display.set_mode((360,400))
pygame.display.set_caption("FIRST_GAME")
clock = pygame.time.Clock()



surface_2=pygame.image.load('сайт/i.jpeg')
font = pygame.font.Font('EduNSWACTCursive-Bold.ttf',24)
text_surface = font.render('Game Over', False, ("#2F0000"))

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    screen.blit(text_surface,(180,250))
    screen.blit(surface_2,(0,-140))

    pygame.display.update()
    clock.tick(60)