import pygame
import random


WIDTH = 1000
HEIGHT = 700

ROAD_LEFT = 250
ROAD_RIGHT = 750
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

LANE_COUNT = 4
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT

FINISH_DISTANCE = 3000


class Player:
    def __init__(self, color):
        self.width = 55
        self.height = 95

        self.lane = 1

        self.x = self.get_lane_x(self.lane)
        self.y = HEIGHT - 150

        # Base speed from previous practices
        self.base_speed = 260.0
        self.speed = self.base_speed

        self.color = color

        self.shield = False

        self.nitro_active = False
        self.nitro_timer = 0

        self.rect = pygame.Rect(
            int(self.x),
            int(self.y),
            self.width,
            self.height
        )

    def get_lane_x(self, lane):
        return (
            ROAD_LEFT
            + lane * LANE_WIDTH
            + (LANE_WIDTH - self.width) // 2
        )

    def move_left(self):
        if self.lane > 0:
            self.lane -= 1

    def move_right(self):
        if self.lane < LANE_COUNT - 1:
            self.lane += 1

    def update(self, dt):
        target_x = self.get_lane_x(self.lane)

        # Fast and smooth lane changing
        movement = 30 * dt
        self.x += (target_x - self.x) * min(1, movement)

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        if self.nitro_active:
            self.nitro_timer -= dt

            if self.nitro_timer <= 0:
                self.nitro_active = False
                self.speed = self.base_speed

    def activate_nitro(self):
        self.nitro_active = True
        self.nitro_timer = 4.0
        self.speed = self.base_speed * 1.8

    def draw(self, screen):
        # Shield
        if self.shield:
            pygame.draw.circle(
                screen,
                (70, 200, 255),
                self.rect.center,
                43,
                4
            )

        # Car body
        pygame.draw.rect(
            screen,
            self.color,
            self.rect,
            border_radius=10
        )

        # Windshield
        window_rect = pygame.Rect(
            self.rect.x + 10,
            self.rect.y + 12,
            self.width - 20,
            25
        )

        pygame.draw.rect(
            screen,
            (30, 35, 45),
            window_rect,
            border_radius=5
        )

        # Wheels
        wheel_color = (20, 20, 20)

        pygame.draw.rect(
            screen,
            wheel_color,
            (
                self.rect.x - 5,
                self.rect.y + 15,
                7,
                22
            )
        )

        pygame.draw.rect(
            screen,
            wheel_color,
            (
                self.rect.right - 2,
                self.rect.y + 15,
                7,
                22
            )
        )

        pygame.draw.rect(
            screen,
            wheel_color,
            (
                self.rect.x - 5,
                self.rect.bottom - 38,
                7,
                22
            )
        )

        pygame.draw.rect(
            screen,
            wheel_color,
            (
                self.rect.right - 2,
                self.rect.bottom - 38,
                7,
                22
            )
        )


class TrafficCar:
    def __init__(self, lane, speed):
        self.width = 55
        self.height = 95

        self.lane = lane

        self.x = (
            ROAD_LEFT
            + lane * LANE_WIDTH
            + (LANE_WIDTH - self.width) // 2
        )

        self.y = random.randint(-600, -120)

        self.speed = speed

        self.rect = pygame.Rect(
            int(self.x),
            int(self.y),
            self.width,
            self.height
        )

        self.color = random.choice(
            [
                (40, 120, 255),
                (255, 210, 40),
                (180, 60, 220),
                (40, 200, 100),
                (255, 120, 40)
            ]
        )

    def update(self, dt, road_speed):
        self.y += (
            self.speed + road_speed
        ) * dt

        self.rect.y = int(self.y)

    def draw(self, screen):
        pygame.draw.rect(
            screen,
            self.color,
            self.rect,
            border_radius=10
        )

        window = pygame.Rect(
            self.rect.x + 10,
            self.rect.y + 12,
            self.width - 20,
            25
        )

        pygame.draw.rect(
            screen,
            (25, 25, 30),
            window,
            border_radius=5
        )

        wheel_color = (20, 20, 20)

        pygame.draw.rect(
            screen,
            wheel_color,
            (
                self.rect.x - 5,
                self.rect.y + 18,
                7,
                20
            )
        )

        pygame.draw.rect(
            screen,
            wheel_color,
            (
                self.rect.right - 2,
                self.rect.y + 18,
                7,
                20
            )
        )


class Obstacle:
    TYPES = [
        "barrier",
        "oil",
        "pothole",
        "speed_bump"
    ]

    def __init__(self, lane, obstacle_type=None):
        self.lane = lane

        self.type = (
            obstacle_type
            if obstacle_type
            else random.choice(self.TYPES)
        )

        self.width = 65
        self.height = 35

        self.x = (
            ROAD_LEFT
            + lane * LANE_WIDTH
            + (LANE_WIDTH - self.width) // 2
        )

        self.y = random.randint(-600, -100)

        self.rect = pygame.Rect(
            int(self.x),
            int(self.y),
            self.width,
            self.height
        )

    def update(self, dt, road_speed):
        self.y += road_speed * dt
        self.rect.y = int(self.y)

    def draw(self, screen):
        if self.type == "barrier":
            pygame.draw.rect(
                screen,
                (220, 60, 50),
                self.rect,
                border_radius=5
            )

            for i in range(3):
                x = self.rect.x + i * 22

                pygame.draw.line(
                    screen,
                    (255, 220, 50),
                    (x, self.rect.bottom),
                    (x + 15, self.rect.top),
                    6
                )

        elif self.type == "oil":
            pygame.draw.ellipse(
                screen,
                (15, 15, 20),
                self.rect
            )

            pygame.draw.ellipse(
                screen,
                (50, 50, 60),
                (
                    self.rect.x + 8,
                    self.rect.y + 8,
                    self.rect.width - 20,
                    self.rect.height - 18
                )
            )

        elif self.type == "pothole":
            pygame.draw.ellipse(
                screen,
                (25, 25, 25),
                self.rect
            )

            pygame.draw.ellipse(
                screen,
                (10, 10, 10),
                (
                    self.rect.x + 8,
                    self.rect.y + 5,
                    self.rect.width - 16,
                    self.rect.height - 10
                )
            )

        elif self.type == "speed_bump":
            pygame.draw.rect(
                screen,
                (240, 180, 40),
                self.rect,
                border_radius=8
            )

            for x in range(
                self.rect.x + 5,
                self.rect.right,
                15
            ):
                pygame.draw.line(
                    screen,
                    (30, 30, 30),
                    (x, self.rect.top),
                    (x, self.rect.bottom),
                    4
                )


class PowerUp:
    TYPES = [
        "nitro",
        "shield",
        "repair"
    ]

    def __init__(self, lane):
        self.type = random.choice(
            self.TYPES
        )

        self.width = 38
        self.height = 38

        self.x = (
            ROAD_LEFT
            + lane * LANE_WIDTH
            + (LANE_WIDTH - self.width) // 2
        )

        self.y = random.randint(
            -600,
            -100
        )

        self.rect = pygame.Rect(
            int(self.x),
            int(self.y),
            self.width,
            self.height
        )

        self.timer = 8.0

    def update(self, dt, road_speed):
        self.y += road_speed * dt

        self.rect.y = int(self.y)

        self.timer -= dt

    def draw(self, screen):
        colors = {
            "nitro": (50, 150, 255),
            "shield": (80, 220, 255),
            "repair": (70, 220, 100)
        }

        color = colors[self.type]

        pygame.draw.circle(
            screen,
            color,
            self.rect.center,
            20
        )

        if self.type == "nitro":
            points = [
                (
                    self.rect.centerx + 8,
                    self.rect.top + 5
                ),
                (
                    self.rect.centerx - 3,
                    self.rect.centery
                ),
                (
                    self.rect.centerx + 4,
                    self.rect.centery
                ),
                (
                    self.rect.centerx - 8,
                    self.rect.bottom - 5
                ),
                (
                    self.rect.centerx + 2,
                    self.rect.centery + 2
                ),
                (
                    self.rect.centerx - 1,
                    self.rect.centery + 2
                )
            ]

            pygame.draw.polygon(
                screen,
                WHITE,
                points
            )

        elif self.type == "shield":
            pygame.draw.circle(
                screen,
                WHITE,
                self.rect.center,
                11,
                3
            )

        elif self.type == "repair":
            pygame.draw.line(
                screen,
                WHITE,
                (
                    self.rect.centerx - 10,
                    self.rect.centery
                ),
                (
                    self.rect.centerx + 10,
                    self.rect.centery
                ),
                5
            )

            pygame.draw.line(
                screen,
                WHITE,
                (
                    self.rect.centerx,
                    self.rect.centery - 10
                ),
                (
                    self.rect.centerx,
                    self.rect.centery + 10
                ),
                5
            )


class RoadEvent:
    TYPES = [
        "moving_barrier",
        "nitro_strip",
        "speed_zone"
    ]

    def __init__(self):
        self.type = random.choice(
            self.TYPES
        )

        self.lane = random.randint(
            0,
            LANE_COUNT - 1
        )

        self.width = 90
        self.height = 30

        self.x = (
            ROAD_LEFT
            + self.lane * LANE_WIDTH
            + (LANE_WIDTH - self.width) // 2
        )

        self.y = -100

        self.rect = pygame.Rect(
            int(self.x),
            int(self.y),
            self.width,
            self.height
        )

        self.direction = random.choice(
            [-1, 1]
        )

    def update(self, dt, road_speed):
        self.y += road_speed * dt

        if self.type == "moving_barrier":
            self.x += (
                self.direction * 70 * dt
            )

            min_x = ROAD_LEFT + 5
            max_x = (
                ROAD_RIGHT
                - self.width
                - 5
            )

            if (
                self.x <= min_x
                or self.x >= max_x
            ):
                self.direction *= -1

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def draw(self, screen):
        if self.type == "moving_barrier":
            pygame.draw.rect(
                screen,
                (200, 50, 50),
                self.rect,
                border_radius=6
            )

            pygame.draw.line(
                screen,
                (255, 220, 50),
                (
                    self.rect.left + 10,
                    self.rect.bottom - 5
                ),
                (
                    self.rect.right - 10,
                    self.rect.top + 5
                ),
                5
            )

        elif self.type == "nitro_strip":
            pygame.draw.rect(
                screen,
                (40, 160, 255),
                self.rect,
                border_radius=6
            )

            for x in range(
                self.rect.x + 5,
                self.rect.right,
                15
            ):
                pygame.draw.line(
                    screen,
                    WHITE,
                    (
                        x,
                        self.rect.top + 5
                    ),
                    (
                        x,
                        self.rect.bottom - 5
                    ),
                    3
                )

        elif self.type == "speed_zone":
            pygame.draw.rect(
                screen,
                (240, 190, 40),
                self.rect,
                border_radius=6
            )


class Game:
    def __init__(self, settings):
        self.settings = settings

        self.player = Player(
            self.get_car_color()
        )

        self.traffic = []
        self.obstacles = []
        self.powerups = []
        self.events = []

        self.distance = 0.0

        self.coins = 0

        self.score = 0

        self.bonus_score = 0

        # Three lives
        self.lives = 3

        self.spawn_timer = 0.5
        self.obstacle_timer = 1.0
        self.powerup_timer = 4.0
        self.event_timer = 7.0

        self.road_offset = 0

        self.game_over = False
        self.finished = False

    def get_car_color(self):
        colors = {
            "red": (220, 50, 50),
            "blue": (50, 100, 230),
            "green": (50, 190, 100),
            "yellow": (240, 200, 50)
        }

        return colors.get(
            self.settings.get(
                "car_color",
                "red"
            ),
            colors["red"]
        )

    def get_difficulty_multiplier(self):
        difficulty = self.settings.get(
            "difficulty",
            "normal"
        )

        if difficulty == "easy":
            return 0.75

        if difficulty == "hard":
            return 1.35

        return 1.0

    def get_current_speed(self):
        difficulty_multiplier = (
            self.get_difficulty_multiplier()
        )

        progression = min(
            1.8,
            1.0 + self.distance / FINISH_DISTANCE
        )

        return (
            self.player.speed
            * difficulty_multiplier
            * progression
        )

    def safe_lane(self):
        occupied_lanes = []

        for car in self.traffic:
            if car.y < 180:
                occupied_lanes.append(
                    car.lane
                )

        for obstacle in self.obstacles:
            if obstacle.y < 180:
                occupied_lanes.append(
                    obstacle.lane
                )

        available = [
            lane
            for lane in range(LANE_COUNT)
            if lane not in occupied_lanes
        ]

        if available:
            return random.choice(
                available
            )

        # Never intentionally spawn directly
        # in the player's current lane
        available = [
            lane
            for lane in range(LANE_COUNT)
            if lane != self.player.lane
        ]

        return random.choice(
            available
        )

    def spawn_traffic(self):
        difficulty = (
            self.get_difficulty_multiplier()
        )

        lane = self.safe_lane()

        speed = random.uniform(
            80,
            150
        ) * difficulty

        self.traffic.append(
            TrafficCar(
                lane,
                speed
            )
        )

    def spawn_obstacle(self):
        lane = self.safe_lane()

        self.obstacles.append(
            Obstacle(lane)
        )

    def spawn_powerup(self):
        lane = self.safe_lane()

        self.powerups.append(
            PowerUp(lane)
        )

    def spawn_event(self):
        self.events.append(
            RoadEvent()
        )

    def update(self, dt):
        if (
            self.game_over
            or self.finished
        ):
            return

        self.player.update(dt)

        speed = self.get_current_speed()

        self.road_offset += (
            speed * dt
        )

        if self.road_offset >= 80:
            self.road_offset -= 80

        # Distance
        self.distance += (
            speed * dt * 0.035
        )

        # Timers
        self.spawn_timer -= dt
        self.obstacle_timer -= dt
        self.powerup_timer -= dt
        self.event_timer -= dt

        difficulty = (
            self.get_difficulty_multiplier()
        )

        # Traffic becomes more frequent
        # as the player progresses
        traffic_interval = max(
            0.45,
            1.15
            - self.distance / 2500
        )

        traffic_interval /= difficulty

        if self.spawn_timer <= 0:
            self.spawn_traffic()

            self.spawn_timer = (
                traffic_interval
            )

        # Obstacles
        obstacle_interval = max(
            0.6,
            1.7
            - self.distance / 2200
        )

        obstacle_interval /= difficulty

        if self.obstacle_timer <= 0:
            self.spawn_obstacle()

            self.obstacle_timer = (
                obstacle_interval
            )

        # Power-ups
        if self.powerup_timer <= 0:
            self.spawn_powerup()

            self.powerup_timer = (
                random.uniform(5, 9)
            )

        # Dynamic events
        if self.event_timer <= 0:
            self.spawn_event()

            self.event_timer = (
                random.uniform(8, 13)
            )

        # Update objects
        for car in self.traffic:
            car.update(
                dt,
                speed
            )

        for obstacle in self.obstacles:
            obstacle.update(
                dt,
                speed
            )

        for powerup in self.powerups:
            powerup.update(
                dt,
                speed
            )

        for event in self.events:
            event.update(
                dt,
                speed
            )

        self.handle_collisions()

        self.remove_old_objects()

        # Final score
        self.score = int(
            self.distance * 2
            + self.coins * 100
            + self.bonus_score
        )

        if self.distance >= FINISH_DISTANCE:
            self.finished = True

    def handle_player_hit(self):
        if self.player.shield:
            self.player.shield = False
            return

        self.lives -= 1

        # Small reset after collision
        self.player.x = (
            self.player.get_lane_x(
                self.player.lane
            )
        )

        self.player.rect.x = int(
            self.player.x
        )

        if self.lives <= 0:
            self.game_over = True

    def handle_collisions(self):
        player_rect = self.player.rect

        # Traffic collision
        for car in self.traffic[:]:

            if player_rect.colliderect(
                car.rect
            ):
                self.handle_player_hit()

                self.traffic.remove(
                    car
                )

                break

        # Obstacles
        for obstacle in self.obstacles[:]:

            if player_rect.colliderect(
                obstacle.rect
            ):

                if obstacle.type == "oil":
                    self.player.speed *= 0.75

                elif (
                    obstacle.type
                    == "speed_bump"
                ):
                    self.player.speed *= 0.85

                else:
                    self.handle_player_hit()

                self.obstacles.remove(
                    obstacle
                )

                break

        # Power-ups
        for powerup in self.powerups[:]:

            if player_rect.colliderect(
                powerup.rect
            ):
                self.collect_powerup(
                    powerup.type
                )

                self.powerups.remove(
                    powerup
                )

                break

        # Road events
        for event in self.events[:]:

            if player_rect.colliderect(
                event.rect
            ):

                if (
                    event.type
                    == "nitro_strip"
                ):
                    self.player.activate_nitro()

                elif (
                    event.type
                    == "speed_zone"
                ):
                    self.player.speed *= 0.9

                elif (
                    event.type
                    == "moving_barrier"
                ):
                    self.handle_player_hit()

                self.events.remove(
                    event
                )

                break

    def collect_powerup(self, powerup_type):
        if powerup_type == "nitro":

            self.player.activate_nitro()

            self.bonus_score += 150

        elif powerup_type == "shield":

            self.player.shield = True

            self.bonus_score += 150

        elif powerup_type == "repair":

            if self.lives < 3:
                self.lives += 1

            self.bonus_score += 200

    def add_coin(self):
        self.coins += 1

        self.bonus_score += 100

        # Coin collection increases speed,
        # as required by previous practice.
        self.player.base_speed += 8

        if not self.player.nitro_active:
            self.player.speed = (
                self.player.base_speed
            )

    def remove_old_objects(self):
        self.traffic = [
            car
            for car in self.traffic
            if car.y < HEIGHT + 120
        ]

        self.obstacles = [
            obstacle
            for obstacle in self.obstacles
            if obstacle.y < HEIGHT + 120
        ]

        self.powerups = [
            powerup
            for powerup in self.powerups
            if (
                powerup.y < HEIGHT + 120
                and powerup.timer > 0
            )
        ]

        self.events = [
            event
            for event in self.events
            if event.y < HEIGHT + 120
        ]

    def draw_road(self, screen):
        # Grass
        screen.fill(
            (40, 130, 55)
        )

        # Road
        pygame.draw.rect(
            screen,
            (55, 55, 60),
            (
                ROAD_LEFT,
                0,
                ROAD_WIDTH,
                HEIGHT
            )
        )

        # Road borders
        pygame.draw.rect(
            screen,
            (245, 245, 245),
            (
                ROAD_LEFT,
                0,
                5,
                HEIGHT
            )
        )

        pygame.draw.rect(
            screen,
            (245, 245, 245),
            (
                ROAD_RIGHT - 5,
                0,
                5,
                HEIGHT
            )
        )

        # Lane markings
        for lane in range(
            1,
            LANE_COUNT
        ):
            x = (
                ROAD_LEFT
                + lane * LANE_WIDTH
            )

            y = (
                self.road_offset
                - 80
            )

            while y < HEIGHT:
                pygame.draw.rect(
                    screen,
                    (230, 230, 230),
                    (
                        x - 3,
                        int(y),
                        6,
                        40
                    )
                )

                y += 80

    def draw(self, screen):
        self.draw_road(screen)

        # Events
        for event in self.events:
            event.draw(screen)

        # Obstacles
        for obstacle in self.obstacles:
            obstacle.draw(screen)

        # Power-ups
        for powerup in self.powerups:
            powerup.draw(screen)

        # Traffic
        for car in self.traffic:
            car.draw(screen)

        # Player
        self.player.draw(screen)