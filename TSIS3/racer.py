import pygame
import random
from persistence import save_score

pygame.init()

WIDTH, HEIGHT = 400, 600
FPS = 60

WHITE = (255, 255, 255)
GRAY = (50, 50, 50)
BLACK = (0, 0, 0)

def run_game():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Racer")
    clock = pygame.time.Clock()

    # === ИЗОБРАЖЕНИЯ ===
    player_img = pygame.transform.scale(
        pygame.image.load("assets/player.png"), (50, 80)
    )
    enemy_img = pygame.transform.scale(
        pygame.image.load("assets/enemy.png"), (50, 80)
    )

    coin_imgs = {
        1: pygame.transform.scale(pygame.image.load("assets/coin1.png"), (30, 30)),
        2: pygame.transform.scale(pygame.image.load("assets/coin2.png"), (30, 30)),
        3: pygame.transform.scale(pygame.image.load("assets/coin3.png"), (30, 30)),
    }

    oil_img = pygame.transform.scale(
        pygame.image.load("assets/oil.png"), (40, 40)
    )

    barrier_img = pygame.transform.scale(
        pygame.image.load("assets/barrier.png"), (50, 50)
    )

    nitro_img = pygame.transform.scale(
        pygame.image.load("assets/nitro.png"), (40, 40)
    )

    shield_img = pygame.transform.scale(
        pygame.image.load("assets/shield.png"), (40, 40)
    )

    repair_img = pygame.transform.scale(
        pygame.image.load("assets/repair.png"), (40, 40)
    )

    # === ИГРОК ===
    player_x = WIDTH // 2 - 25
    player_y = HEIGHT - 100
    player_speed = 5
    base_speed = 5
    player_speed = base_speed
    slow_timer = 0
    active_power = None
    power_timer = 0
    

    # === ВРАГИ ===
    enemies = []
    for _ in range(3):
        enemies.append({
            "x": random.randint(50, WIDTH - 50),
            "y": random.randint(-600, -100)
        })

    enemy_speed = 5

    obstacles = []
    for _ in range(2):
        obstacles.append({
            "x": random.randint(50, WIDTH - 50),
            "y": random.randint(-600, -100),
            "type": random.choice(["oil", "barrier"])
        })

    powerups = []
    for _ in range(2):
        powerups.append({
            "x": random.randint(50, WIDTH - 50),
            "y": random.randint(-800, -100),
            "type": random.choice(["nitro", "shield", "repair"])
        })
    # === МОНЕТА ===
    coin_x = random.randint(50, WIDTH - 50)
    coin_y = -100
    coin_speed = 4
    coin_value = random.choice([1, 2, 3])

    # === СЧЁТ ===
    score = 0
    font = pygame.font.SysFont(None, 36)
    last_speed_increase = 0

    # === ДОРОГА ===
    road_y = 0

    running = True
    name = input("Enter your name: ")
    while running:
        clock.tick(FPS)

        # события
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        
        # ===== СКОРОСТЬ (ВАЖНО) =====
        player_speed = base_speed

        # масло
        if slow_timer > 0:
            player_speed = 2
            slow_timer -= 1

        # nitro перекрывает всё
        if active_power == "nitro":
            player_speed = base_speed + 3

        # управление
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < WIDTH - 50:
            player_x += player_speed

        

        # движение врагов

        
        

        for enemy in enemies:
            enemy["y"] += enemy_speed

            if enemy["y"] > HEIGHT:
                enemy["y"] = -100
                enemy["x"] = random.randint(50, WIDTH - 50)
        
        for obs in obstacles:
            obs["y"] += enemy_speed

            if obs["y"] > HEIGHT:
                obs["y"] = -100
                obs["x"] = random.randint(50, WIDTH - 50)
                obs["type"] = random.choice(["oil", "barrier"])
        
        for p in powerups:
            p["y"] += enemy_speed

            if p["y"] > HEIGHT:
                p["y"] = -100
                p["x"] = random.randint(50, WIDTH - 50)
                p["type"] = random.choice(["nitro", "shield", "repair"])
        # движение монеты
        coin_y += coin_speed
        if coin_y > HEIGHT:
            coin_y = -100
            coin_x = random.randint(50, WIDTH - 50)
            coin_value = random.choice([1, 2, 3])

        # столкновения
        player_rect = pygame.Rect(player_x, player_y, 50, 80)

        for enemy in enemies:
            enemy_rect = pygame.Rect(enemy["x"], enemy["y"], 50, 80)
            if player_rect.colliderect(enemy_rect):
                if active_power == "shield":
                    active_power = None
                    continue
                print("GAME OVER")
                save_score(name, score)
                running = False

        coin_rect = pygame.Rect(coin_x, coin_y, 30, 30)

        if player_rect.colliderect(coin_rect):
            score += coin_value
            coin_y = -100
            coin_x = random.randint(50, WIDTH - 50)
            coin_value = random.choice([1, 2, 3])

        for obs in obstacles:
            obs_rect = pygame.Rect(obs["x"], obs["y"], 40, 40)

            if player_rect.colliderect(obs_rect):
                if obs["type"] == "oil":
                    slow_timer = 60   # замедление
                else:
                    print("CRASH!")
                    running = False
        
        for p in powerups:
            p_rect = pygame.Rect(p["x"], p["y"], 40, 40)

            if player_rect.colliderect(p_rect):
                active_power = p["type"]

                if active_power == "nitro":
                    power_timer = 180   # 3 секунды

                elif active_power == "shield":
                    power_timer = 300   # 5 секунд

                elif active_power == "repair":
                    slow_timer = 0   # просто "восстановление"

                p["y"] = -100

        # усложнение
        
        if active_power == "shield":
            pass

        if power_timer > 0:
            power_timer -= 1
        else:
            active_power = None

        if score // 5 > last_speed_increase:
            enemy_speed += 0.5
            last_speed_increase = score // 5

        # отрисовка
        screen.fill(WHITE)

        road_y += 5
        if road_y >= HEIGHT:
            road_y = 0

        pygame.draw.rect(screen, GRAY, (0, road_y, WIDTH, HEIGHT))
        pygame.draw.rect(screen, GRAY, (0, road_y - HEIGHT, WIDTH, HEIGHT))

        for i in range(0, HEIGHT, 40):
            pygame.draw.rect(screen, WHITE, (WIDTH // 2 - 5, i + road_y % 40, 10, 20))

        screen.blit(player_img, (player_x, player_y))

        for enemy in enemies:
            screen.blit(enemy_img, (enemy["x"], enemy["y"]))

        screen.blit(coin_imgs[coin_value], (coin_x, coin_y))

        text = font.render(f"Coins: {score}", True, BLACK)
        screen.blit(text, (WIDTH - text.get_width() - 10, 10))

        for obs in obstacles:
            if obs["type"] == "oil":
                screen.blit(oil_img, (obs["x"], obs["y"]))
            else:
                screen.blit(barrier_img, (obs["x"], obs["y"]))

        

        for p in powerups:
            if p["type"] == "nitro":
                screen.blit(nitro_img, (p["x"], p["y"]))
            elif p["type"] == "shield":
                screen.blit(shield_img, (p["x"], p["y"]))
            else:
                screen.blit(repair_img, (p["x"], p["y"]))

        

        if active_power:
            txt = font.render(f"Power: {active_power}", True, BLACK)
            screen.blit(txt, (10, 10))

        pygame.display.update()
    pygame.quit()