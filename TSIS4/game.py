import pygame
import random
from db import save_score, get_best_score

pygame.init()

WIDTH, HEIGHT = 600, 600
CELL = 20

WHITE = (255,255,255)
GREEN = (0,200,0)
RED = (200,0,0)
BLACK = (0,0,0)

def run_game(username):
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake")

    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 30)

    snake = [(100,100)]
    direction = (0, 0)

    food = (random.randrange(0, WIDTH, CELL),
            random.randrange(0, HEIGHT, CELL))

    poison = (random.randrange(0, WIDTH, CELL),
              random.randrange(0, HEIGHT, CELL))

    # ⚡ power-ups
    powerup = None
    powerup_type = None
    powerup_spawn_time = 0

    active_power = None
    power_start_time = 0

    # 🧱 obstacles
    obstacles = []

    score = 0
    level = 1
    speed = 5

    best = get_best_score(username)

    running = True
    while running:
        clock.tick(speed)

        # события
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    direction = (0, -CELL)
                if event.key == pygame.K_DOWN:
                    direction = (0, CELL)
                if event.key == pygame.K_LEFT:
                    direction = (-CELL, 0)
                if event.key == pygame.K_RIGHT:
                    direction = (CELL, 0)

        # движение
        if direction != (0,0):
            head = (snake[0][0] + direction[0],
                    snake[0][1] + direction[1])
            snake.insert(0, head)

            # стена
            if (head[0] < 0 or head[0] >= WIDTH or
                head[1] < 0 or head[1] >= HEIGHT):
                if active_power == "shield":
                    active_power = None
                else:
                    break

            # тело
            if head in snake[1:]:
                if active_power == "shield":
                    active_power = None
                else:
                    break

            # 🧱 obstacles collision
            if head in obstacles:
                if active_power == "shield":
                    active_power = None
                else:
                    break

            # еда
            if head == food:
                score += 1
                food = (random.randrange(0, WIDTH, CELL),
                        random.randrange(0, HEIGHT, CELL))
            else:
                snake.pop()

            # poison
            if head == poison:
                if len(snake) > 2:
                    snake.pop()
                    snake.pop()
                else:
                    break

                poison = (random.randrange(0, WIDTH, CELL),
                          random.randrange(0, HEIGHT, CELL))

        # ⚡ power-up spawn
        if powerup is None and random.random() < 0.01:
            powerup = (random.randrange(0, WIDTH, CELL),
                       random.randrange(0, HEIGHT, CELL))
            powerup_type = random.choice(["speed", "slow", "shield"])
            powerup_spawn_time = pygame.time.get_ticks()

        # исчезает
        if powerup and pygame.time.get_ticks() - powerup_spawn_time > 8000:
            powerup = None

        # подбор
        if powerup and direction != (0,0) and head == powerup:
            active_power = powerup_type
            power_start_time = pygame.time.get_ticks()
            powerup = None

            if active_power == "speed":
                speed += 3
            elif active_power == "slow":
                speed = max(3, speed - 2)

        # длительность
        if active_power in ["speed", "slow"]:
            if pygame.time.get_ticks() - power_start_time > 5000:
                speed = 5
                active_power = None

        # уровень + obstacles
        if score % 5 == 0 and score != 0:
            level += 1
            speed = min(speed + 0.5, 10)

            if level >= 3:
                obstacles = []
                for _ in range(level):
                    x = random.randrange(0, WIDTH, CELL)
                    y = random.randrange(0, HEIGHT, CELL)

                    # не спавним на змее
                    if (x, y) not in snake:
                        obstacles.append((x, y))

        # отрисовка
        screen.fill(WHITE)

        # snake
        for s in snake:
            pygame.draw.rect(screen, GREEN, (*s, CELL, CELL))

        # food
        pygame.draw.rect(screen, RED, (*food, CELL, CELL))

        # poison
        pygame.draw.rect(screen, (100,0,0), (*poison, CELL, CELL))

        # 🧱 obstacles draw
        for obs in obstacles:
            pygame.draw.rect(screen, BLACK, (*obs, CELL, CELL))

        # power-up draw
        if powerup:
            if powerup_type == "speed":
                color = (0,0,255)
            elif powerup_type == "slow":
                color = (255,255,0)
            else:
                color = (0,255,255)

            pygame.draw.rect(screen, color, (*powerup, CELL, CELL))

        # текст
        screen.blit(font.render(f"Score: {score}", True, BLACK), (10,10))
        screen.blit(font.render(f"Level: {level}", True, BLACK), (10,40))
        screen.blit(font.render(f"Best: {best}", True, BLACK), (10,70))

        if active_power:
            screen.blit(font.render(f"Power: {active_power}", True, BLACK), (10,100))

        pygame.display.update()

    save_score(username, score, level)
    pygame.quit()