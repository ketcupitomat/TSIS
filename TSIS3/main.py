import pygame
from racer import run_game
from ui import show_leaderboard

pygame.init()

screen = pygame.display.set_mode((400, 600))
pygame.display.set_caption("Menu")

font = pygame.font.SysFont(None, 40)
clock = pygame.time.Clock()

running = True
while running:
    clock.tick(60)

    screen.fill((255, 255, 255))

    play = font.render("1 - Play", True, (0, 0, 0))
    lead = font.render("2 - Leaderboard", True, (0, 0, 0))
    quit_t = font.render("ESC - Quit", True, (0, 0, 0))

    screen.blit(play, (100, 200))
    screen.blit(lead, (100, 260))
    screen.blit(quit_t, (100, 320))

    pygame.display.update()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                run_game()
            elif event.key == pygame.K_2:
                show_leaderboard(screen)
            elif event.key == pygame.K_ESCAPE:
                running = False

pygame.quit()