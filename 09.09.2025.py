import pygame
import sys
import random

pygame.init()

WIDTH, HEIGHT = 700, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Game")

rect = pygame.Rect(310, 410, 65, 65)

list = []

speed = 5
speed_a = 7

bullets = []  # список для пуль
bullets_speed = 8
shoot_delay = 10  # задержка между выстрелами (меньше = быстрее)
shoot_timer = 0   # счётчик

for i in range(10):
    x = random.randint(0, 550)
    list.append(pygame.Rect(x, 0, 30, 25))

clock = pygame.time.Clock()
FPS = 60

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]:
        rect.x -= speed
    if keys[pygame.K_RIGHT]:
        rect.x += speed

    for enemy in list:
        enemy.y += 3

    # автоматическая стрельба пулями
    shoot_timer += 1
    if shoot_timer >= shoot_delay:
        bullet = pygame.Rect(rect.centerx - 5, rect.y, 10, 20)
        bullets.append(bullet)
        shoot_timer = 0

    # движение пуль вверх
    for bullet in bullets[:]:
        bullet.y -= bullets_speed
        if bullet.y < 0:  # если улетела за экран
            bullets.remove(bullet)

    screen.fill("White")
    pygame.draw.rect(screen, "Black", rect)

    for r in list:
        pygame.draw.rect(screen, "blue", r)

    for bullet in bullets:
        pygame.draw.rect(screen, "Red", bullet)

    pygame.display.flip()
    clock.tick(FPS)
