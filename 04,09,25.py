import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 600, 600
CELL_SIZE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Змейка со стенами")

clock = pygame.time.Clock()

GREEN = (0, 200, 0)
DARK_GREEN = (0, 150, 0)
BLACK = (0, 0, 0)
GRAY = (120, 120, 120)
WHITE = (255, 255, 255)
RED = (200, 0, 0)

font = pygame.font.SysFont("arialblack", 48, bold=True)

snake = [(100, 100), (80, 100), (60, 100)]
direction = "RIGHT"

fruit = (random.randrange(0, WIDTH // CELL_SIZE) * CELL_SIZE,
         random.randrange(0, HEIGHT // CELL_SIZE) * CELL_SIZE)

obstacles = []
def new_obstacles():
    global obstacles
    obstacles = []
    for _ in range(5):
        ox = random.randrange(0, WIDTH // CELL_SIZE - 4) * CELL_SIZE
        oy = random.randrange(0, HEIGHT // CELL_SIZE - 4) * CELL_SIZE
        length = random.randint(3, 4)
        horizontal = random.choice([True, False])
        wall = []
        for i in range(length):
            if horizontal:
                wall.append((ox + i * CELL_SIZE, oy))
            else:
                wall.append((ox, oy + i * CELL_SIZE))
        obstacles.extend(wall)

new_obstacles()

def draw_snake():
    for (x, y) in snake:
        pygame.draw.rect(screen, GREEN, (x, y, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(screen, DARK_GREEN, (x, y, CELL_SIZE, CELL_SIZE), 2)

def draw_fruit():
    pygame.draw.rect(screen, RED, (fruit[0], fruit[1], CELL_SIZE, CELL_SIZE))

def draw_obstacles():
    for (x, y) in obstacles:
        pygame.draw.rect(screen, GRAY, (x, y, CELL_SIZE, CELL_SIZE))

def game_over_screen():
    text = font.render("GAME OVER", True, WHITE)
    rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    screen.blit(text, rect)
    pygame.display.flip()
    pygame.time.wait(3000)
    pygame.quit()
    sys.exit()

running = True
while running:
    clock.tick(10)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_w] and direction != "DOWN":
        direction = "UP"
    if keys[pygame.K_s] and direction != "UP":
        direction = "DOWN"
    if keys[pygame.K_a] and direction != "RIGHT":
        direction = "LEFT"
    if keys[pygame.K_d] and direction != "LEFT":
        direction = "RIGHT"

    head_x, head_y = snake[0]
    if direction == "UP":
        head_y -= CELL_SIZE
    if direction == "DOWN":
        head_y += CELL_SIZE
    if direction == "LEFT":
        head_x -= CELL_SIZE
    if direction == "RIGHT":
        head_x += CELL_SIZE

    new_head = (head_x, head_y)

    if (head_x < 0 or head_x >= WIDTH or head_y < 0 or head_y >= HEIGHT or
        new_head in snake or new_head in obstacles):
        game_over_screen()

    snake.insert(0, new_head)

    if new_head == fruit:
        fruit = (random.randrange(0, WIDTH // CELL_SIZE) * CELL_SIZE,
                 random.randrange(0, HEIGHT // CELL_SIZE) * CELL_SIZE)
        new_obstacles()
    else:
        snake.pop()

    screen.fill(BLACK)
    draw_snake()
    draw_fruit()
    draw_obstacles()
    pygame.display.flip()

pygame.quit()