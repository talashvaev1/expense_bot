import pygame
import random
pygame.init()

screen = pygame.display.set_mode((400, 400))
clock = pygame.time.Clock()

rect = pygame.Rect(150, 370, 100, 10)
rect_two = pygame.Rect(random.randint(0, 380), 20, 20, 20)
font = pygame.font.Font('EduNSWACTCursive-Bold.ttf',10)
score = 0
running = True
while running:
    screen.fill((255, 255, 255))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        rect.x -= 5
    if keys[pygame.K_RIGHT]:
        rect.x += 5


    rect_two.y += 5
    if rect_two.y >= 380:
        text_2 = font.render('GAME OVER', True, (0, 0, 0))
        screen.blit(text_2, (10, 10))
        score = 0

    if rect.colliderect(rect_two):
        rect_two.y = 20
        rect_two.x = random.randint(0, 380)
        score += 1
    print(score)


    font = pygame.font.SysFont('Arial', 20)
    text = font.render('Score: ' + str(score), True, (0, 0, 0))
    screen.blit(text,(150,10))

    pygame.draw.rect(screen, (0, 0, 0), rect)
    pygame.draw.circle(screen, (0, 255, 255), rect_two.center, 10)
    pygame.display.flip()
    clock.tick(30)

pygame.quit()