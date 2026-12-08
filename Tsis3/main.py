
import pygame
import sys

from racer import RacerGame
from ui import GameUI
from persistence import (
    load_settings,
    save_settings,
    load_leaderboard,
    save_score
)


pygame.init()

# Window settings
WIDTH = 600
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game - TSIS3")

clock = pygame.time.Clock()

# Load saved data
settings = load_settings()
leaderboard = load_leaderboard()

ui = GameUI()

# Game states
MENU = "menu"
USERNAME = "username"
PLAYING = "playing"
SETTINGS = "settings"
LEADERBOARD = "leaderboard"
GAME_OVER = "game_over"

state = MENU

username = ""
game = None
score_saved = False

running = True


def start_game():
    global game, state, score_saved

    game = RacerGame(settings)
    score_saved = False
    state = PLAYING


def get_score():
    if game is None:
        return 0

    return game.coins * 10 + game.distance


while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Keyboard events
        if event.type == pygame.KEYDOWN:

            if state == USERNAME:
                if event.key == pygame.K_RETURN:
                    if username.strip():
                        start_game()

                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]

                elif event.unicode.isprintable():
                    if len(username) < 12:
                        username += event.unicode

            elif state == PLAYING:
                if event.key == pygame.K_LEFT:
                    game.move_left()

                elif event.key == pygame.K_RIGHT:
                    game.move_right()

        # Mouse events
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if state == MENU:
                buttons = ui.draw_main_menu(screen)

                if buttons["play"].collidepoint(mouse_pos):
                    username = ""
                    state = USERNAME

                elif buttons["leaderboard"].collidepoint(mouse_pos):
                    leaderboard = load_leaderboard()
                    state = LEADERBOARD

                elif buttons["settings"].collidepoint(mouse_pos):
                    state = SETTINGS

                elif buttons["quit"].collidepoint(mouse_pos):
                    running = False

            elif state == SETTINGS:
                buttons = ui.draw_settings(screen, settings)

                if buttons["sound"].collidepoint(mouse_pos):
                    settings["sound"] = not settings["sound"]
                    save_settings(settings)

                elif buttons["color"].collidepoint(mouse_pos):
                    colors = ["red", "blue", "green", "yellow"]
                    current = colors.index(settings["car_color"])
                    settings["car_color"] = colors[
                        (current + 1) % len(colors)
                    ]
                    save_settings(settings)

                elif buttons["difficulty"].collidepoint(mouse_pos):
                    difficulties = ["easy", "medium", "hard"]
                    current = difficulties.index(
                        settings["difficulty"]
                    )
                    settings["difficulty"] = difficulties[
                        (current + 1) % len(difficulties)
                    ]
                    save_settings(settings)

                elif buttons["back"].collidepoint(mouse_pos):
                    state = MENU

            elif state == LEADERBOARD:
                back_button = ui.draw_leaderboard(
                    screen, leaderboard
                )

                if back_button.collidepoint(mouse_pos):
                    state = MENU

            elif state == GAME_OVER:
                buttons = ui.draw_game_over(
                    screen,
                    get_score(),
                    game.distance,
                    game.coins
                )

                if buttons["retry"].collidepoint(mouse_pos):
                    start_game()

                elif buttons["menu"].collidepoint(mouse_pos):
                    state = MENU

    # Update and draw
    if state == MENU:
        ui.draw_main_menu(screen)

    elif state == USERNAME:
        ui.draw_username_entry(screen, username)

    elif state == SETTINGS:
        ui.draw_settings(screen, settings)

    elif state == LEADERBOARD:
        ui.draw_leaderboard(screen, leaderboard)

    elif state == PLAYING:
        game.update()
        game.draw(screen)

        if game.game_over:
            state = GAME_OVER

            if not score_saved:
                score = get_score()

                save_score(
                    username,
                    score,
                    game.distance
                )

                leaderboard = load_leaderboard()
                score_saved = True

    elif state == GAME_OVER:
        ui.draw_game_over(
            screen,
            get_score(),
            game.distance,
            game.coins
        )

    pygame.display.flip()
    clock.tick(60)


pygame.quit()
sys.exit()