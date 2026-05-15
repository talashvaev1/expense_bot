import pygame
pygame.init()

# Экран
screen = pygame.display.set_mode((400, 400))
clock = pygame.time.Clock()

# (x=150, y=150, width=100, height=60)
rect = pygame.Rect(150, 150, 100, 60)
rectangle = pygame.Rect(0, 0 , 50, 50)

running = True
while running:
    screen.fill((135, 205,255 ))  # white screen

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Клавиша когда нажата
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a]:
        rect.x -= 5
    if keys[pygame.K_d]:
        rect.x += 5
    if keys[pygame.K_w]:
        rect.y -= 5
    if keys[pygame.K_s]:
        rect.y += 5
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        rectangle.x -= 5
    if keys[pygame.K_RIGHT]:
        rectangle.x += 5
    if keys[pygame.K_UP]:
        rectangle.y -= 5
    if keys[pygame.K_DOWN]:
        rectangle.y += 5

    # Draw rectangle
    pygame.draw.rect(screen, (0, 0, 255), rect)
    pygame.draw.rect(screen, (0, 20, 255), rectangle)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()