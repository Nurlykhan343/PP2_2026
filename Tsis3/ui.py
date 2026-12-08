
import pygame


# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (120, 120, 120)
DARK_GRAY = (40, 40, 40)
RED = (220, 50, 50)
GREEN = (40, 180, 80)
BLUE = (50, 120, 220)
YELLOW = (240, 200, 40)


class GameUI:
    def __init__(self):
        self.title_font = pygame.font.SysFont("Arial", 48, bold=True)
        self.font = pygame.font.SysFont("Arial", 28)
        self.small_font = pygame.font.SysFont("Arial", 21)

    def draw_text(self, screen, text, font, color, x, y):
        image = font.render(str(text), True, color)
        rect = image.get_rect(center=(x, y))
        screen.blit(image, rect)

    def draw_button(self, screen, text, x, y, width=240, height=55):
        rect = pygame.Rect(x - width // 2, y - height // 2, width, height)

        pygame.draw.rect(screen, BLUE, rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)

        self.draw_text(screen, text, self.font, WHITE, x, y)

        return rect

    def draw_main_menu(self, screen):
        screen.fill(BLACK)

        self.draw_text(
            screen, "RACER GAME",
            self.title_font, YELLOW, 300, 130
        )

        buttons = {
            "play": self.draw_button(screen, "PLAY", 300, 270),
            "leaderboard": self.draw_button(
                screen, "LEADERBOARD", 300, 350
            ),
            "settings": self.draw_button(
                screen, "SETTINGS", 300, 430
            ),
            "quit": self.draw_button(screen, "QUIT", 300, 510)
        }

        return buttons

    def draw_settings(self, screen, settings):
        screen.fill(BLACK)

        self.draw_text(
            screen, "SETTINGS",
            self.title_font, YELLOW, 300, 100
        )

        sound_text = "ON" if settings["sound"] else "OFF"

        self.draw_text(
            screen, f"Sound: {sound_text}",
            self.font, WHITE, 300, 230
        )

        self.draw_text(
            screen, f"Car color: {settings['car_color']}",
            self.font, WHITE, 300, 310
        )

        self.draw_text(
            screen, f"Difficulty: {settings['difficulty']}",
            self.font, WHITE, 300, 390
        )

        buttons = {
            "sound": self.draw_button(screen, "CHANGE SOUND", 300, 470),
            "color": self.draw_button(screen, "CHANGE COLOR", 300, 540),
            "difficulty": self.draw_button(
                screen, "CHANGE DIFFICULTY", 300, 610
            ),
            "back": self.draw_button(screen, "BACK", 300, 675, 160, 45)
        }

        return buttons

    def draw_leaderboard(self, screen, scores):
        screen.fill(BLACK)

        self.draw_text(
            screen, "LEADERBOARD",
            self.title_font, YELLOW, 300, 80
        )

        if not scores:
            self.draw_text(
                screen, "No records yet",
                self.font, WHITE, 300, 200
            )

        for index, record in enumerate(scores[:10]):
            name = record.get("name", "Player")
            score = record.get("score", 0)
            distance = record.get("distance", 0)

            text = (
                f"{index + 1}. {name}  "
                f"Score: {score}  Distance: {distance}"
            )

            self.draw_text(
                screen, text, self.small_font,
                WHITE, 300, 155 + index * 42
            )

        return self.draw_button(screen, "BACK", 300, 650, 160, 45)

    def draw_username_entry(self, screen, username):
        screen.fill(BLACK)

        self.draw_text(
            screen, "ENTER YOUR NAME",
            self.title_font, YELLOW, 300, 200
        )

        pygame.draw.rect(
            screen, WHITE, (100, 300, 400, 60), 2
        )

        self.draw_text(
            screen, username, self.font,
            WHITE, 300, 330
        )

        self.draw_text(
            screen, "Press ENTER to continue",
            self.small_font, GRAY, 300, 420
        )

    def draw_game_over(self, screen, score, distance, coins):
        screen.fill(BLACK)

        self.draw_text(
            screen, "GAME OVER",
            self.title_font, RED, 300, 150
        )

        self.draw_text(
            screen, f"Score: {score}",
            self.font, WHITE, 300, 270
        )

        self.draw_text(
            screen, f"Distance: {distance}",
            self.font, WHITE, 300, 330
        )

        self.draw_text(
            screen, f"Coins: {coins}",
            self.font, WHITE, 300, 390
        )

        buttons = {
            "retry": self.draw_button(screen, "PLAY AGAIN", 300, 500),
            "menu": self.draw_button(screen, "MAIN MENU", 300, 580)
        }

        return buttons