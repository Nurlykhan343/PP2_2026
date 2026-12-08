import pygame
import random


class RacerGame:
    def __init__(self, settings):
        self.width = 600
        self.height = 700

        self.road_width = 400
        self.road_x = (self.width - self.road_width) // 2
        self.lane_width = self.road_width // 3

        # Colors
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.GRAY = (100, 100, 100)
        self.GREEN = (34, 139, 34)
        self.YELLOW = (255, 220, 0)
        self.RED = (220, 0, 0)
        self.BLUE = (30, 30, 220)
        self.GOLD = (255, 200, 0)
        self.ORANGE = (255, 140, 0)

        # Player car
        self.car_width = 50
        self.car_height = 90
        self.car_x = self.width // 2 - self.car_width // 2
        self.car_y = self.height - 130
        self.car_speed = 5
        self.base_car_speed = 5

        self.car_color = self.get_car_color(
            settings.get("car_color", "red")
        )

        # Enemy car
        self.enemy_width = 50
        self.enemy_height = 90
        self.enemy_speed = 5
        self.base_enemy_speed = self.enemy_speed

        # Coins
        self.coin_radius = 15
        self.coin_speed = 5

        self.coin_types = [
            {"color": self.YELLOW, "weight": 1},
            {"color": self.ORANGE, "weight": 3},
            {"color": self.GOLD, "weight": 5}
        ]

        self.coins_collected = 0
        self.current_coin = random.choice(self.coin_types)
        self.coin_x = self.random_road_x(30)
        self.coin_y = -200

        self.speed_increase_threshold = 10
        self.enemy_speed_level = 0

        # Difficulty
        self.difficulty = settings.get("difficulty", "medium")
        self.set_difficulty()

        # Original enemy
        self.enemy_x = self.random_road_x(self.enemy_width)
        self.enemy_y = -100

        # Traffic
        self.traffic_cars = []
        self.obstacles = []

        self.obstacle_types = ["oil", "barrier", "pothole"]

        self.last_spawn = pygame.time.get_ticks()
        self.last_obstacle_spawn = pygame.time.get_ticks()

        # Progress
        self.distance = 0
        self.game_over = False

        # Power-ups
        self.powerups = []
        self.active_powerup = None
        self.powerup_end_time = 0
        self.powerup_duration = 4000

        self.last_powerup_spawn = pygame.time.get_ticks()
        self.powerup_spawn_delay = 8000

        self.shield_active = False

        # Repair/lives
        self.lives = 1

    @property
    def coins(self):
        return self.coins_collected

    def get_car_color(self, color):
        colors = {
            "red": (220, 0, 0),
            "blue": (30, 30, 220),
            "green": (0, 180, 0),
            "yellow": (255, 220, 0)
        }

        return colors.get(color, (220, 0, 0))

    def random_road_x(self, object_width):
        return random.randint(
            self.road_x + 10,
            self.road_x + self.road_width - object_width - 10
        )

    def set_difficulty(self):
        if self.difficulty == "easy":
            self.spawn_delay = 2500
            self.obstacle_delay = 3500
        elif self.difficulty == "hard":
            self.spawn_delay = 1000
            self.obstacle_delay = 1500
        else:
            self.spawn_delay = 1800
            self.obstacle_delay = 2500

    # Player controls
    def move_left(self):
        self.car_x = max(
            self.road_x,
            self.car_x - self.car_speed
        )

    def move_right(self):
        self.car_x = min(
            self.road_x + self.road_width - self.car_width,
            self.car_x + self.car_speed
        )

    def spawn_traffic(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.last_spawn < self.spawn_delay:
            return

        lane = random.randint(0, 2)
        x = self.road_x + lane * self.lane_width + 25

        new_rect = pygame.Rect(
            x, -100, self.enemy_width, self.enemy_height
        )

        safe = True

        for car in self.traffic_cars:
            if abs(car["rect"].y - new_rect.y) < 160:
                safe = False

        for obstacle in self.obstacles:
            if abs(obstacle["rect"].y - new_rect.y) < 140:
                safe = False

        player_rect = pygame.Rect(
            self.car_x, self.car_y,
            self.car_width, self.car_height
        )

        if new_rect.colliderect(player_rect.inflate(20, 100)):
            safe = False

        if safe:
            self.traffic_cars.append({
                "rect": new_rect,
                "speed": self.enemy_speed,
                "color": random.choice([
                    self.BLUE, self.ORANGE, self.YELLOW
                ])
            })

        self.last_spawn = current_time

    def spawn_obstacles(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.last_obstacle_spawn < self.obstacle_delay:
            return

        lane = random.randint(0, 2)
        x = self.road_x + lane * self.lane_width + 45

        obstacle_rect = pygame.Rect(x, -50, 40, 40)

        safe = True

        for car in self.traffic_cars:
            if abs(car["rect"].y - obstacle_rect.y) < 150:
                safe = False

        for obstacle in self.obstacles:
            if abs(obstacle["rect"].y - obstacle_rect.y) < 150:
                safe = False

        player_rect = pygame.Rect(
            self.car_x, self.car_y,
            self.car_width, self.car_height
        )

        if obstacle_rect.colliderect(player_rect.inflate(20, 100)):
            safe = False

        if safe:
            self.obstacles.append({
                "rect": obstacle_rect,
                "type": random.choice(self.obstacle_types),
                "hit": False
            })

        self.last_obstacle_spawn = current_time

    def spawn_powerup(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.last_powerup_spawn < self.powerup_spawn_delay:
            return

        if self.powerups or self.active_powerup is not None:
            return

        powerup_type = random.choice([
            "nitro", "shield", "repair"
        ])

        lane = random.randint(0, 2)
        x = self.road_x + lane * self.lane_width + 45

        new_rect = pygame.Rect(x, -50, 40, 40)

        safe = True

        for car in self.traffic_cars:
            if abs(car["rect"].y - new_rect.y) < 150:
                safe = False

        for obstacle in self.obstacles:
            if abs(obstacle["rect"].y - new_rect.y) < 150:
                safe = False

        if safe:
            self.powerups.append({
                "rect": new_rect,
                "type": powerup_type,
                "created": current_time
            })

        self.last_powerup_spawn = current_time

    def update_powerups(self):
        current_time = pygame.time.get_ticks()

        for powerup in self.powerups[:]:
            powerup["rect"].y += self.enemy_speed

            if current_time - powerup["created"] > 7000:
                self.powerups.remove(powerup)

        if (
            self.active_powerup in ("nitro", "repair")
            and current_time >= self.powerup_end_time
        ):
            if self.active_powerup == "nitro":
                self.enemy_speed = self.base_enemy_speed

            self.active_powerup = None

    def collect_powerup(self, powerup):
        current_time = pygame.time.get_ticks()

        if self.active_powerup is not None:
            return

        powerup_type = powerup["type"]

        if powerup_type == "nitro":
            self.active_powerup = "nitro"
            self.powerup_end_time = current_time + self.powerup_duration
            self.base_enemy_speed = self.enemy_speed
            self.enemy_speed += 4

        elif powerup_type == "shield":
            self.active_powerup = "shield"
            self.shield_active = True

        elif powerup_type == "repair":
            if self.lives < 2:
                self.lives += 1
            elif self.obstacles:
                self.obstacles.pop(0)

            self.active_powerup = "repair"
            self.powerup_end_time = current_time + 1500

    def update_traffic(self):
        for car in self.traffic_cars[:]:
            car["rect"].y += car["speed"]

            if car["rect"].top > self.height:
                self.traffic_cars.remove(car)

        for obstacle in self.obstacles[:]:
            obstacle["rect"].y += self.enemy_speed

            if obstacle["rect"].top > self.height:
                self.obstacles.remove(obstacle)

    def spawn_coin(self):
        self.coin_y = -100
        self.coin_x = self.random_road_x(30)
        self.current_coin = random.choice(self.coin_types)

    def update(self):
        if self.game_over:
            return

        # Keyboard controls
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            self.move_left()

        if keys[pygame.K_RIGHT]:
            self.move_right()

        self.enemy_y += self.enemy_speed

        if self.enemy_y > self.height:
            self.enemy_y = -100
            self.enemy_x = self.random_road_x(self.enemy_width)

        self.coin_y += self.coin_speed

        if self.coin_y > self.height:
            self.spawn_coin()

        self.distance += 1

        self.spawn_traffic()
        self.spawn_obstacles()
        self.spawn_powerup()

        self.update_traffic()
        self.update_powerups()

        # Difficulty scaling
        if self.distance > 0 and self.distance % 1000 == 0:
            self.spawn_delay = max(700, self.spawn_delay - 100)
            self.obstacle_delay = max(900, self.obstacle_delay - 100)

        self.check_collisions()

    def check_collisions(self):
        player_rect = pygame.Rect(
            self.car_x, self.car_y,
            self.car_width, self.car_height
        )

        enemy_rect = pygame.Rect(
            self.enemy_x, self.enemy_y,
            self.enemy_width, self.enemy_height
        )

        coin_rect = pygame.Rect(
            self.coin_x - self.coin_radius,
            self.coin_y - self.coin_radius,
            self.coin_radius * 2,
            self.coin_radius * 2
        )

        # Original enemy collision
        if player_rect.colliderect(enemy_rect):
            self.handle_collision()

        # Traffic collisions
        for car in self.traffic_cars[:]:
            if player_rect.colliderect(car["rect"]):
                self.handle_collision()
                self.traffic_cars.remove(car)
                break

        # Obstacle collisions
        for obstacle in self.obstacles[:]:
            if player_rect.colliderect(obstacle["rect"]):
                if obstacle["type"] == "barrier":
                    self.handle_collision()

                elif obstacle["type"] == "oil":
                    self.car_speed = 2

                elif obstacle["type"] == "pothole":
                    self.car_speed = max(2, self.car_speed - 1)

                self.obstacles.remove(obstacle)
                break

        # Coin collection
        if player_rect.colliderect(coin_rect):
            self.coins_collected += self.current_coin["weight"]

            new_speed_level = (
                self.coins_collected // self.speed_increase_threshold
            )

            if new_speed_level > self.enemy_speed_level:
                self.enemy_speed_level = new_speed_level
                self.enemy_speed += 2
                self.base_enemy_speed += 2

            self.spawn_coin()

        # Power-up collection
        for powerup in self.powerups[:]:
            if player_rect.colliderect(powerup["rect"]):
                if self.active_powerup is None:
                    self.collect_powerup(powerup)
                    self.powerups.remove(powerup)

    def handle_collision(self):
        if self.shield_active:
            self.shield_active = False
            self.active_powerup = None

        elif self.lives > 1:
            self.lives -= 1

        else:
            self.game_over = True

    def draw(self, screen):
        screen.fill(self.GREEN)

        # Road
        pygame.draw.rect(
            screen, self.GRAY,
            (self.road_x, 0, self.road_width, self.height)
        )

        pygame.draw.line(
            screen, self.WHITE,
            (self.road_x, 0),
            (self.road_x, self.height), 5
        )

        pygame.draw.line(
            screen, self.WHITE,
            (self.road_x + self.road_width, 0),
            (self.road_x + self.road_width, self.height), 5
        )

        # Road markings
        for y in range(0, self.height, 100):
            pygame.draw.rect(
                screen, self.YELLOW,
                (self.width // 2 - 5, y, 10, 50)
            )

        # Player
        player_rect = pygame.Rect(
            self.car_x, self.car_y,
            self.car_width, self.car_height
        )

        pygame.draw.rect(
            screen, self.car_color,
            player_rect, border_radius=8
        )

        # Shield visual
        if self.shield_active:
            pygame.draw.ellipse(
                screen, self.BLUE,
                player_rect.inflate(20, 20), 3
            )

        # Original enemy
        enemy_rect = pygame.Rect(
            self.enemy_x, self.enemy_y,
            self.enemy_width, self.enemy_height
        )

        pygame.draw.rect(
            screen, self.BLUE,
            enemy_rect, border_radius=8
        )

        # Additional traffic
        for car in self.traffic_cars:
            pygame.draw.rect(
                screen, car["color"],
                car["rect"], border_radius=8
            )

        # Obstacles
        for obstacle in self.obstacles:
            if obstacle["type"] == "oil":
                color = self.BLACK
            elif obstacle["type"] == "barrier":
                color = self.ORANGE
            else:
                color = (80, 80, 80)

            pygame.draw.rect(
                screen, color,
                obstacle["rect"], border_radius=5
            )

        # Coins
        pygame.draw.circle(
            screen, self.current_coin["color"],
            (self.coin_x, self.coin_y),
            self.coin_radius
        )

        pygame.draw.circle(
            screen, self.WHITE,
            (self.coin_x, self.coin_y),
            self.coin_radius - 7
        )

        # Power-ups
        powerup_colors = {
            "nitro": (0, 200, 255),
            "shield": (100, 100, 255),
            "repair": (0, 255, 100)
        }

        for powerup in self.powerups:
            color = powerup_colors[powerup["type"]]

            pygame.draw.rect(
                screen, color,
                powerup["rect"], border_radius=8
            )

            font = pygame.font.SysFont(None, 24)
            letter = powerup["type"][0].upper()
            text = font.render(letter, True, self.BLACK)

            screen.blit(
                text,
                (powerup["rect"].x + 13,
                 powerup["rect"].y + 10)
            )

        # Information
        font = pygame.font.SysFont(None, 30)

        coin_text = font.render(
            f"Coins: {self.coins_collected}",
            True, self.WHITE
        )

        speed_text = font.render(
            f"Speed: {self.enemy_speed}",
            True, self.WHITE
        )

        distance_text = font.render(
            f"Distance: {self.distance}",
            True, self.WHITE
        )

        lives_text = font.render(
            f"Lives: {self.lives}",
            True, self.WHITE
        )

        screen.blit(coin_text, (430, 20))
        screen.blit(speed_text, (20, 20))
        screen.blit(distance_text, (20, 55))
        screen.blit(lives_text, (20, 90))

        # Active power-up display
        if self.active_powerup:
            if self.active_powerup == "nitro":
                remaining = max(
                    0,
                    (self.powerup_end_time - pygame.time.get_ticks()) / 1000
                )
                status = f"NITRO: {remaining:.1f}s"

            elif self.active_powerup == "shield":
                status = "SHIELD ACTIVE"

            else:
                status = "REPAIR USED"

            power_text = font.render(
                status, True, self.YELLOW
            )

            screen.blit(power_text, (180, 650))