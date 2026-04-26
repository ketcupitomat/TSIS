import pygame
from game import run_game
from db import get_top_scores

pygame.init()

screen = pygame.display.set_mode((600, 600))
font = pygame.font.SysFont(None, 40)
clock = pygame.time.Clock()

username = input("Enter your name: ")

def show_leaderboard():
    scores = get_top_scores()

    running = True
    while running:
        screen.fill((255,255,255))

        y = 50
        for i, s in enumerate(scores):
            text = font.render(f"{i+1}. {s[0]} - {s[1]}", True, (0,0,0))
            screen.blit(text, (50, y))
            y += 40

        screen.blit(font.render("ESC - back", True, (0,0,0)), (50, 500))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return

running = True
while running:
    clock.tick(60)
    screen.fill((255,255,255))

    screen.blit(font.render("1 - Play", True, (0,0,0)), (200,200))
    screen.blit(font.render("2 - Leaderboard", True, (0,0,0)), (200,250))
    screen.blit(font.render("ESC - Exit", True, (0,0,0)), (200,300))

    pygame.display.update()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                run_game(username)
            elif event.key == pygame.K_2:
                show_leaderboard()
            elif event.key == pygame.K_ESCAPE:
                running = False

pygame.quit()