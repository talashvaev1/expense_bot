import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Огонь и Вода")

# Цвета
WHITE = (255, 255, 255)
BLUE = (50, 120, 255)    # Вода
RED = (255, 80, 50)      # Огонь
GREEN = (0, 200, 0)      # Платформа
LAVA = (255, 100, 0)     # Лава
WATER = (0, 180, 255)    # Вода-ловушка
ACID = (0, 200, 100)     # Кислота

# Платформы и ловушки
ground = pygame.Rect(0, HEIGHT - 40, WIDTH, 40)
floor = pygame.Rect(300, 450, 200, 20)

lava = pygame.Rect(150, HEIGHT - 40, 100, 40)   # Лава
water = pygame.Rect(400, HEIGHT - 40, 100, 40)  # Вода-ловушка
acid = pygame.Rect(650, HEIGHT - 40, 100, 40)   # Кислота

# Игроки
cube_start = (100, HEIGHT - 90)
cube2_start = (200, HEIGHT - 90)

cube = pygame.Rect(*cube_start, 40, 50)   # Вода
cube2 = pygame.Rect(*cube2_start, 40, 50) # Огонь

# Физика
speed_x = 5
gravity = 0.8
jump_strength = -15

vel_y, vel_y2 = 0, 0
on_ground, on_floor = False, False
on_ground2, on_floor2 = False, False

clock = pygame.time.Clock()
FPS = 60

def reset_positions():
    global cube, cube2, vel_y, vel_y2
    cube.topleft = cube_start
    cube2.topleft = cube2_start
    vel_y = 0
    vel_y2 = 0

while True:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()

    # Управление водой (стрелки + пробел)
    if keys[pygame.K_LEFT]:
        cube.x -= speed_x
    if keys[pygame.K_RIGHT]:
        cube.x += speed_x
    if keys[pygame.K_SPACE] and (on_ground or on_floor):
        vel_y = jump_strength
        on_ground = False
        on_floor = False

    # Управление огнем (A, D, W)
    if keys[pygame.K_a]:
        cube2.x -= speed_x
    if keys[pygame.K_d]:
        cube2.x += speed_x
    if keys[pygame.K_w] and (on_ground2 or on_floor2):
        vel_y2 = jump_strength
        on_ground2 = False
        on_floor2 = False

    # Физика воды
    vel_y += gravity
    cube.y += vel_y
    on_ground = on_floor = False
    if cube.colliderect(ground):
        cube.bottom = ground.top
        vel_y = 0
        on_ground = True
    if cube.colliderect(floor):
        cube.bottom = floor.top
        vel_y = 0
        on_floor = True

    # Физика огня
    vel_y2 += gravity
    cube2.y += vel_y2
    on_ground2 = on_floor2 = False
    if cube2.colliderect(ground):
        cube2.bottom = ground.top
        vel_y2 = 0
        on_ground2 = True
    if cube2.colliderect(floor):
        cube2.bottom = floor.top
        vel_y2 = 0
        on_floor2 = True

    # Ловушки
    if cube.colliderect(lava):
        reset_positions()  # Вода умирает
    if cube2.colliderect(water):
        reset_positions()  # Огонь умирает

    # Рисование
    screen.fill(WHITE)
    pygame.draw.rect(screen, BLUE, cube)    # Вода
    pygame.draw.rect(screen, RED, cube2)    # Огонь
    pygame.draw.rect(screen, GREEN, ground) # Земля
    pygame.draw.rect(screen, GREEN, floor)  # Платформа

    pygame.draw.rect(screen, LAVA, lava)    # Лава
    pygame.draw.rect(screen, WATER, water)  # Вода-ловушка
    pygame.draw.rect(screen, ACID, acid)    # Кислота

    pygame.display.flip()
