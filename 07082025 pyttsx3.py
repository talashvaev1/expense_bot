import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Огонь и Вода — Уровень")
clock = pygame.time.Clock()

PLAYER_WIDTH, PLAYER_HEIGHT = 40, 40
GRAVITY = 0.5
JUMP_POWER = -10
MOVE_SPEED = 4

# стартовые позиции
water_start = pygame.Rect(50, 520, PLAYER_WIDTH, PLAYER_HEIGHT)
fire_start = pygame.Rect(120, 520, PLAYER_WIDTH, PLAYER_HEIGHT)
fire = fire_start.copy()
water = water_start.copy()

fire_vel_y = 0
water_vel_y = 0
on_ground_fire = False
on_ground_water = False

# двери
fire_door = pygame.Rect(740, 60, 40, 60)
water_door = pygame.Rect(820, 60, 40, 60)

# платформы (теперь их больше)
platforms = [
    pygame.Rect(0, 560, 900, 40),
    pygame.Rect(150, 480, 200, 20),
    pygame.Rect(400, 480, 150, 20),
    pygame.Rect(300, 400, 200, 20),
    pygame.Rect(550, 400, 200, 20),
    pygame.Rect(200, 320, 200, 20),
    pygame.Rect(450, 320, 200, 20),
    pygame.Rect(700, 240, 150, 20),
    pygame.Rect(500, 180, 150, 20),
    pygame.Rect(700, 140, 200, 20),
]

# ловушки
lava = [
    pygame.Rect(350, 540, 80, 20),
    pygame.Rect(450, 380, 100, 20),
]

water_traps = [
    pygame.Rect(600, 540, 80, 20),
    pygame.Rect(250, 300, 100, 20),
]

fire_done = False
water_done = False

def reset_level():
    global fire, water, fire_vel_y, water_vel_y, fire_done, water_done
    fire = fire_start.copy()
    water = water_start.copy()
    fire_vel_y = 0
    water_vel_y = 0
    fire_done = False
    water_done = False

def apply_gravity(player, vel_y):
    vel_y += GRAVITY
    player.y += vel_y
    return vel_y

def check_platform_collision(player, vel_y):
    for platform in platforms:
        if player.colliderect(platform) and vel_y >= 0:
            player.bottom = platform.top
            return 0, True
    return vel_y, False

running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    # огонь
    if keys[pygame.K_a]:
        fire.x -= MOVE_SPEED
    if keys[pygame.K_d]:
        fire.x += MOVE_SPEED
    if keys[pygame.K_w] and on_ground_fire:
        fire_vel_y = JUMP_POWER

    # вода
    if keys[pygame.K_LEFT]:
        water.x -= MOVE_SPEED
    if keys[pygame.K_RIGHT]:
        water.x += MOVE_SPEED
    if keys[pygame.K_UP] and on_ground_water:
        water_vel_y = JUMP_POWER

    # физика
    fire_vel_y = apply_gravity(fire, fire_vel_y)
    water_vel_y = apply_gravity(water, water_vel_y)

    # смерть от ловушек
    for l in lava:
        if water.colliderect(l):
            reset_level()
    for wt in water_traps:
        if fire.colliderect(wt):
            reset_level()

    # смерть при падении
    if fire.top > HEIGHT or water.top > HEIGHT:
        reset_level()

    # проверка столкновений с платформами
    fire_vel_y, on_ground_fire = check_platform_collision(fire, fire_vel_y)
    water_vel_y, on_ground_water = check_platform_collision(water, water_vel_y)

    # проверка дверей
    if fire.colliderect(fire_door):
        fire_done = True
    if water.colliderect(water_door):
        water_done = True
    if fire_done and water_done:
        running = False

    # отрисовка
    screen.fill((30, 30, 30))

    for platform in platforms:
        pygame.draw.rect(screen, (150, 150, 150), platform)

    for l in lava:
        pygame.draw.rect(screen, (255, 100, 0), l)

    for wt in water_traps:
        pygame.draw.rect(screen, (0, 150, 255), wt)

    pygame.draw.rect(screen, (200, 50, 50), fire_door)
    pygame.draw.rect(screen, (50, 50, 200), water_door)

    pygame.draw.rect(screen, (255, 0, 0), fire)
    pygame.draw.rect(screen, (0, 0, 255), water)

    pygame.display.flip()

pygame.quit()
sys.exit()