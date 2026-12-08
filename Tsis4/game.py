
import pygame
import random

from db import save_result, get_personal_best


def run_game(username, personal_best):

    screen = pygame.display.get_surface()

    WIDTH = screen.get_width()
    HEIGHT = screen.get_height()

    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)
    GREEN = (0, 200, 0)
    DARK_GREEN = (0, 120, 0)
    RED = (220, 0, 0)
    DARK_RED = (120, 0, 0)
    GRAY = (100, 100, 100)
    YELLOW = (255, 220, 0)
    CYAN = (0, 220, 255)
    BLUE = (50, 100, 255)
    GOLD = (255, 200, 0)

    CELL_SIZE = 20
    FPS = 10

    COLS = WIDTH // CELL_SIZE
    ROWS = HEIGHT // CELL_SIZE

    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 30)
    big_font = pygame.font.SysFont(None, 65)

    snake = [(10, 10), (9, 10), (8, 10)]
    direction = (1, 0)

    score = 0
    level = 1

    game_over = False
    result_saved = False
    playing = True

    # Power-up settings
    powerup = None
    powerup_type = None
    powerup_spawn_time = 0
    powerup_disappear_time = 0

    active_effect = None
    effect_end_time = 0

    def generate_food():
        while True:
            position = (
                random.randint(0, COLS - 1),
                random.randint(0, ROWS - 1)
            )

            if position not in snake:
                return position

    def generate_poison():
        while True:
            position = (
                random.randint(0, COLS - 1),
                random.randint(0, ROWS - 1)
            )

            if position not in snake and position != food:
                return position

    def generate_powerup():
        while True:
            position = (
                random.randint(0, COLS - 1),
                random.randint(0, ROWS - 1)
            )

            if (
                position not in snake
                and position != food
                and position != poison
            ):
                return position

    food = generate_food()
    poison = generate_poison()

    # Main game loop
    while playing:

        current_time = pygame.time.get_ticks()

        # Remove expired effects
        if (
            active_effect in ("speed", "slow")
            and current_time >= effect_end_time
        ):
            active_effect = None

        # Power-up disappears after 8 seconds
        if (
            powerup is not None
            and current_time >= powerup_disappear_time
        ):
            powerup = None
            powerup_type = None

        # Randomly spawn power-ups
        if (
            powerup is None
            and current_time >= powerup_spawn_time
            and not game_over
        ):
            powerup = generate_powerup()

            powerup_type = random.choice([
                "speed",
                "slow",
                "shield"
            ])

            powerup_disappear_time = current_time + 8000

            powerup_spawn_time = (
                current_time + random.randint(7000, 12000)
            )

        # Event handling
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return

            if event.type == pygame.KEYDOWN:

                if not game_over:

                    if event.key == pygame.K_UP and direction != (0, 1):
                        direction = (0, -1)

                    elif event.key == pygame.K_DOWN and direction != (0, -1):
                        direction = (0, 1)

                    elif event.key == pygame.K_LEFT and direction != (1, 0):
                        direction = (-1, 0)

                    elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                        direction = (1, 0)

                else:

                    if event.key == pygame.K_SPACE:

                        snake = [(10, 10), (9, 10), (8, 10)]
                        direction = (1, 0)

                        score = 0
                        level = 1
                        FPS = 10

                        food = generate_food()
                        poison = generate_poison()

                        powerup = None
                        powerup_type = None
                        powerup_spawn_time = current_time + 5000

                        active_effect = None
                        effect_end_time = 0

                        game_over = False
                        result_saved = False

                    elif event.key == pygame.K_ESCAPE:
                        playing = False

        if not game_over:

            head_x = snake[0][0] + direction[0]
            head_y = snake[0][1] + direction[1]

            new_head = (head_x, head_y)

            # Check wall collision
            wall_collision = (
                head_x < 0 or head_x >= COLS
                or head_y < 0 or head_y >= ROWS
            )

            if not wall_collision:

                eating_food = new_head == food
                eating_poison = new_head == poison
                eating_powerup = new_head == powerup

                body_to_check = (
                    snake if (eating_food or eating_poison)
                    else snake[:-1]
                )

                self_collision = new_head in body_to_check

            else:
                eating_food = False
                eating_poison = False
                eating_powerup = False
                self_collision = False

            # Shield protects from one collision
            if wall_collision or self_collision:

                if active_effect == "shield":

                    active_effect = None

                    # Return snake to a safe position
                    center_x = COLS // 2
                    center_y = ROWS // 2

                    snake = [
                        (center_x, center_y),
                        (center_x - 1, center_y),
                        (center_x - 2, center_y)
                    ]

                    direction = (1, 0)

                else:
                    game_over = True

            else:

                snake.insert(0, new_head)

                # Normal food
                if eating_food:

                    score += 1
                    food = generate_food()

                    new_level = score // 3 + 1

                    if new_level > level:
                        level = new_level
                        FPS += 3

                # Poison food
                elif eating_poison:

                    snake = snake[:-2]

                    if len(snake) <= 1:
                        game_over = True

                    else:
                        poison = generate_poison()

                # Power-up collection
                elif eating_powerup:

                    active_effect = powerup_type

                    if active_effect in ("speed", "slow"):
                        effect_end_time = current_time + 5000

                    powerup = None
                    powerup_type = None

                else:
                    snake.pop()

        # Save result only once
        if game_over and not result_saved:

            try:
                save_result(username, score, level)

                personal_best = get_personal_best(username)

                print("Result saved successfully!")
                print("Score:", score)
                print("Level:", level)
                print("Personal Best:", personal_best)

            except Exception as e:
                print("Database error:", e)

            result_saved = True

        # Draw background
        screen.fill(BLACK)

        # Draw grid
        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(
                screen, GRAY, (x, 0), (x, HEIGHT), 1
            )

        for y in range(0, HEIGHT, CELL_SIZE):
            pygame.draw.line(
                screen, GRAY, (0, y), (WIDTH, y), 1
            )

        # Draw snake
        for index, segment in enumerate(snake):

            x = segment[0] * CELL_SIZE
            y = segment[1] * CELL_SIZE

            color = DARK_GREEN if index == 0 else GREEN

            pygame.draw.rect(
                screen,
                color,
                (x, y, CELL_SIZE, CELL_SIZE)
            )

        # Draw normal food
        pygame.draw.rect(
            screen,
            RED,
            (
                food[0] * CELL_SIZE,
                food[1] * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )
        )

        # Draw poison food
        pygame.draw.rect(
            screen,
            DARK_RED,
            (
                poison[0] * CELL_SIZE,
                poison[1] * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )
        )

        # Draw power-up
        if powerup is not None:

            powerup_colors = {
                "speed": CYAN,
                "slow": BLUE,
                "shield": GOLD
            }

            pygame.draw.rect(
                screen,
                powerup_colors[powerup_type],
                (
                    powerup[0] * CELL_SIZE,
                    powerup[1] * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE
                )
            )

        # Display information
        score_text = font.render(
            f"Score: {score}", True, WHITE
        )

        level_text = font.render(
            f"Level: {level}", True, YELLOW
        )

        best_text = font.render(
            f"Personal Best: {personal_best}", True, WHITE
        )

        screen.blit(score_text, (10, 10))
        screen.blit(level_text, (WIDTH - 130, 10))
        screen.blit(best_text, (10, 40))

        # Display active power-up
        if active_effect is not None:

            effect_names = {
                "speed": "SPEED BOOST!",
                "slow": "SLOW MOTION!",
                "shield": "SHIELD ACTIVE!"
            }

            effect_text = font.render(
                effect_names[active_effect],
                True,
                GOLD
            )

            screen.blit(
                effect_text,
                (10, 70)
            )

        # Game Over screen
        if game_over:

            game_over_text = big_font.render(
                "GAME OVER", True, RED
            )

            restart_text = font.render(
                "SPACE - Retry", True, WHITE
            )

            menu_text = font.render(
                "ESC - Main Menu", True, WHITE
            )

            screen.blit(
                game_over_text,
                (WIDTH // 2 - 140, HEIGHT // 2 - 70)
            )

            screen.blit(
                restart_text,
                (WIDTH // 2 - 90, HEIGHT // 2 + 10)
            )

            screen.blit(
                menu_text,
                (WIDTH // 2 - 100, HEIGHT // 2 + 50)
            )

        pygame.display.flip()

        # Apply power-up speed
        current_fps = FPS

        if active_effect == "speed":
            current_fps = FPS * 1.8

        elif active_effect == "slow":
            current_fps = max(3, FPS * 0.5)

        clock.tick(int(current_fps))