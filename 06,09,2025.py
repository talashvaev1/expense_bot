import pygame
import random
import math

pygame.init()

screen = pygame.display.set_mode((800, 800))
pygame.display.set_caption("One Rectangle")
clock = pygame.time.Clock()

rect = pygame.Rect(740, 355, 30, 100)
rect_two = pygame.Rect(30, 355, 30, 100)
rect_three = pygame.Rect(400, 400, 10, 10)
rect_four = pygame.Rect(400, 0, 10, 800)
rect_five = pygame.Rect(0, 275, 30, 250)
rect_six = pygame.Rect(365,365,80,80)
rect_seven = pygame.Rect(770, 275, 30, 250)

ball_speed = 5

lives = 3
lives_2 = 3

score_left = 0
score_right = 0

font = pygame.font.SysFont("Arial", 40)
font2 = pygame.font.SysFont("Arial", 40)
font3 = pygame.font.SysFont("Arial", 40)

angle = random.uniform(0, 2 * math.pi)
ball_speed_x = ball_speed * math.cos(angle)
ball_speed_y = ball_speed * math.sin(angle)

running = True
while running:
    screen.fill(("Green"))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False


        if lives <= 0:
            print("Game Over")
            running = False


            if lives_2 <= 0:
                print("Game Over")
                running = False


    keys = pygame.key.get_pressed()
    if keys[pygame.K_s] and rect.y + rect.height < 800:
        rect.y += 5
    if keys[pygame.K_w] and rect.y > 0:
        rect.y -= 5

    if keys[pygame.K_DOWN] and rect_two.y + rect_two.height < 800:
        rect_two.y += 5
    if keys[pygame.K_UP] and rect_two.y > 0:
        rect_two.y -= 5

    rect_three.x += ball_speed_x
    rect_three.y += ball_speed_y

    if rect_three.x <= 0:
        rect_three.center = 400,400
        angle = random.uniform(1, 10 * math.pi)
        ball_speed_x = ball_speed * math.cos(angle)
        ball_speed_y = ball_speed * math.sin(angle)

    if rect_three.x >= 800:
        rect_three.center = 400,400
        angle = random.uniform(1, 10 * math.pi)
        ball_speed_x = ball_speed * math.cos(angle)
        ball_speed_y = ball_speed * math.sin(angle)

    if rect_three.colliderect(rect_seven):
        score_left += 1
        lives_2 -= 1
        rect_three.center = 400,400
        angle = random.uniform(0, 2 * math.pi)
        ball_speed_x = ball_speed * math.cos(angle)
        ball_speed_y = ball_speed * math.sin(angle)

    if rect_three.colliderect(rect_five):
        score_right += 1
        lives -= 1
        rect_three.center = 400,400
        angle = random.uniform(0, 2 * math.pi)
        ball_speed_x = ball_speed * math.cos(angle)
        ball_speed_y = ball_speed * math.sin(angle)

    if rect_three.y <= 0 or rect_three.y + rect_three.height >= 800:
        ball_speed_y = -ball_speed_y

    if rect_three.colliderect(rect) or rect_three.colliderect(rect_two):
        ball_speed_x = -ball_speed_x

    pygame.draw.rect(screen, ('white'), rect_four)
    pygame.draw.circle(screen, (255,255,255), rect_six.center, 80,5)
    pygame.draw.rect(screen, (255, 0, 0), rect)
    pygame.draw.rect(screen, ('blue'), rect_two)
    pygame.draw.circle(screen, ('yellow'), rect_three.center, 20)
    pygame.draw.rect(screen, ("white"), rect_five)
    pygame.draw.rect(screen, ("white"), rect_seven)

    lives_text2 = font2.render("Lives: " + str(lives_2), True, (255,255,255))
    screen.blit(lives_text2, (680,0))
    lives_text = font.render("Lives: " + str(lives), True, (255,255,255))
    screen.blit(lives_text, lives_text.get_rect())
    score_text = font.render(f"{score_left} : {score_right}", True, "white")
    screen.blit(score_text, (400 - score_text.get_width() // 2, 20))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
