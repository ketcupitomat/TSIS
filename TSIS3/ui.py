import pygame
from persistence import load_scores

def show_leaderboard(screen):
    scores = load_scores()
    font = pygame.font.SysFont(None, 36)

    running = True
    while running:
        screen.fill((255, 255, 255))

        y = 50
        for i, s in enumerate(scores):
            text = font.render(f"{i+1}. {s['name']} - {s['score']}", True, (0, 0, 0))
            screen.blit(text, (50, y))
            y += 40

        back = font.render("Press ESC to exit", True, (0, 0, 0))
        screen.blit(back, (50, 500))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return