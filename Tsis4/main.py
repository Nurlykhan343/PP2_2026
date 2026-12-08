
import pygame
import sys

from db import (
    get_or_create_player,
    get_personal_best,
    get_top_scores
)

pygame.init()

WIDTH = 600
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - TSIS4")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
BLACK = (0, 0, 0)
GRAY = (150, 150, 150)

font = pygame.font.SysFont("Arial", 28)
small_font = pygame.font.SysFont("Arial", 20)

username = ""
active_screen = "menu"
personal_best = 0


def draw_text(text, x, y, color=WHITE, selected_font=font):
    image = selected_font.render(str(text), True, color)
    screen.blit(image, (x, y))


def main_menu():
    screen.fill(BLACK)

    draw_text("SNAKE GAME", 190, 100, GREEN)
    draw_text("Enter username:", 190, 230)

    pygame.draw.rect(screen, WHITE, (150, 280, 300, 45), 2)
    draw_text(username, 165, 285, GREEN)

    draw_text("Press ENTER to continue", 145, 370, GRAY, small_font)
    draw_text("Press ESC to quit", 195, 420, GRAY, small_font)


def leaderboard_screen():
    screen.fill(BLACK)

    draw_text("LEADERBOARD - TOP 10", 110, 40, GREEN)

    scores = get_top_scores()

    if not scores:
        draw_text("No scores yet!", 220, 120)

    for i, row in enumerate(scores):
        name, score, level, date = row

        text = f"{i + 1}. {name} - {score} pts - Level {level}"
        draw_text(text, 35, 110 + i * 42, WHITE, small_font)

    draw_text("Press ESC to return", 175, 620, GRAY, small_font)


def run_game():
    global personal_best

    try:
        get_or_create_player(username)
        personal_best = get_personal_best(username)
        print("Personal Best:", personal_best)

    except Exception as e:
        print("Database error:", e)
        return

    from game import run_game

    run_game(username, personal_best)


running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if active_screen == "menu":

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_RETURN and username.strip():
                    run_game()

                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.key == pygame.K_ESCAPE:
                    running = False

                elif event.unicode.isprintable() and len(username) < 50:
                    username += event.unicode

        elif active_screen == "leaderboard":

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    active_screen = "menu"

    if active_screen == "menu":
        main_menu()

    elif active_screen == "leaderboard":
        leaderboard_screen()

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
sys.exit()