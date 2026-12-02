import random
import pygame

from config import (
    GAME_X, GAME_Y, GAME_WIDTH, GAME_HEIGHT,
    GRID_SIZE, GRID_COLUMNS, GRID_ROWS,
    STARTING_SPEED, SPEED_INCREASE, FOODS_PER_LEVEL,
    FOOD_DISAPPEAR_TIME, POWERUP_FIELD_DURATION,
    POWERUP_EFFECT_DURATION,
    ARENA_COLOR, GRID_COLOR, WHITE, GREEN, BLUE,
    YELLOW, PURPLE, CYAN, POISON_COLOR, OBSTACLE_COLOR
)


class Food:
    def __init__(self, position, food_type, points, lifetime=None):
        self.position = position
        self.type = food_type
        self.points = points
        self.spawned_at = pygame.time.get_ticks()
        self.lifetime = lifetime

    def expired(self):
        return (
            self.lifetime is not None
            and pygame.time.get_ticks() - self.spawned_at >= self.lifetime
        )

    def color(self):
        return {
            "normal": GREEN,
            "gold": YELLOW,
            "bonus": PURPLE,
            "poison": POISON_COLOR
        }.get(self.type, WHITE)

    def draw(self, screen):
        x, y = self.position
        rect = pygame.Rect(
            GAME_X + x * GRID_SIZE,
            GAME_Y + y * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.circle(screen, self.color(), rect.center, GRID_SIZE // 2 - 3)

        if self.type == "poison":
            cx, cy = rect.center
            pygame.draw.line(screen, WHITE, (cx - 5, cy - 5), (cx + 5, cy + 5), 3)
            pygame.draw.line(screen, WHITE, (cx + 5, cy - 5), (cx - 5, cy + 5), 3)


class PowerUp:
    TYPES = ("speed", "slow", "shield")

    def __init__(self, position):
        self.position = position
        self.type = random.choice(self.TYPES)
        self.spawned_at = pygame.time.get_ticks()

    def expired(self):
        return pygame.time.get_ticks() - self.spawned_at >= POWERUP_FIELD_DURATION

    def color(self):
        return {
            "speed": BLUE,
            "slow": CYAN,
            "shield": YELLOW
        }[self.type]

    def draw(self, screen):
        x, y = self.position
        rect = pygame.Rect(
            GAME_X + x * GRID_SIZE,
            GAME_Y + y * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.rect(screen, self.color(), rect, border_radius=5)
        cx, cy = rect.center

        if self.type == "speed":
            pygame.draw.polygon(
                screen, WHITE,
                [(cx + 6, cy - 9), (cx - 3, cy), (cx + 3, cy), (cx - 6, cy + 9)]
            )
        elif self.type == "slow":
            pygame.draw.circle(screen, WHITE, (cx, cy), 7, 2)
            pygame.draw.line(screen, WHITE, (cx, cy), (cx, cy - 5), 2)
            pygame.draw.line(screen, WHITE, (cx, cy), (cx + 4, cy + 3), 2)
        else:
            pygame.draw.circle(screen, WHITE, (cx, cy), 8, 2)


class Obstacle:
    def __init__(self, position):
        self.position = position

    def draw(self, screen):
        x, y = self.position
        rect = pygame.Rect(
            GAME_X + x * GRID_SIZE,
            GAME_Y + y * GRID_SIZE,
            GRID_SIZE,
            GRID_SIZE
        )
        pygame.draw.rect(screen, OBSTACLE_COLOR, rect)
        pygame.draw.rect(screen, (45, 45, 50), rect, 2)
        pygame.draw.line(screen, (125, 125, 135), rect.topleft, rect.bottomright, 2)
        pygame.draw.line(screen, (125, 125, 135), rect.topright, rect.bottomleft, 2)


class SnakeGame:
    def __init__(self, settings, username, personal_best):
        self.settings = settings
        self.username = username
        self.personal_best = personal_best
        self.snake_color = tuple(settings["snake_color"])
        self.grid_enabled = bool(settings["grid_overlay"])
        self.reset()

    def reset(self):
        cx = GRID_COLUMNS // 2
        cy = GRID_ROWS // 2

        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)

        self.score = 0
        self.level = 1
        self.food_eaten = 0
        self.speed = STARTING_SPEED
        self.game_over = False
        self.move_accumulator = 0.0

        self.foods = []
        self.powerup = None
        self.obstacles = []

        self.active_power = None
        self.power_effect_until = 0
        self.shield_active = False

        self.spawn_normal_food()
        self.spawn_normal_food()
        self.spawn_poison()

    def occupied_positions(self):
        occupied = set(self.snake)
        occupied.update(o.position for o in self.obstacles)
        occupied.update(f.position for f in self.foods)

        if self.powerup:
            occupied.add(self.powerup.position)

        return occupied

    def safe_position(self):
        occupied = self.occupied_positions()
        candidates = [
            (x, y)
            for y in range(GRID_ROWS)
            for x in range(GRID_COLUMNS)
            if (x, y) not in occupied
        ]
        return random.choice(candidates) if candidates else None

    def spawn_normal_food(self):
        position = self.safe_position()
        if position is None:
            return

        food_type = random.choices(
            ["normal", "gold", "bonus"],
            weights=[65, 25, 10],
            k=1
        )[0]

        if food_type == "normal":
            points, lifetime = 10, None
        elif food_type == "gold":
            points, lifetime = 25, FOOD_DISAPPEAR_TIME
        else:
            points, lifetime = 50, FOOD_DISAPPEAR_TIME

        self.foods.append(
            Food(position, food_type, points, lifetime)
        )

    def spawn_poison(self):
        position = self.safe_position()
        if position is not None:
            self.foods.append(
                Food(position, "poison", 0, FOOD_DISAPPEAR_TIME)
            )

    def spawn_powerup(self):
        if self.powerup is not None:
            return
        position = self.safe_position()
        if position is not None:
            self.powerup = PowerUp(position)

    def spawn_obstacles_for_level(self):
        if self.level < 3:
            return

        self.obstacles.clear()

        count = min(4 + (self.level - 3) * 2, 18)

        head_x, head_y = self.snake[0]
        safe_area = {
            (head_x + dx, head_y + dy)
            for dx in range(-2, 3)
            for dy in range(-2, 3)
            if 0 <= head_x + dx < GRID_COLUMNS
            and 0 <= head_y + dy < GRID_ROWS
        }

        attempts = 0
        while len(self.obstacles) < count and attempts < 2000:
            attempts += 1
            position = (
                random.randrange(GRID_COLUMNS),
                random.randrange(GRID_ROWS)
            )

            if position in safe_area or position in self.snake:
                continue

            if any(o.position == position for o in self.obstacles):
                continue

            self.obstacles.append(Obstacle(position))

    def set_direction(self, direction):
        if direction == (-self.direction[0], -self.direction[1]):
            return
        self.next_direction = direction

    def current_speed(self):
        speed = self.speed
        now = pygame.time.get_ticks()

        if self.active_power == "speed" and now < self.power_effect_until:
            speed *= 1.6
        elif self.active_power == "slow" and now < self.power_effect_until:
            speed *= 0.55
        elif self.active_power == "shield" and now >= self.power_effect_until:
            self.active_power = None

        return speed

    def update(self, dt):
        if self.game_over:
            return

        now = pygame.time.get_ticks()

        if self.active_power and now >= self.power_effect_until:
            self.active_power = None

        self.foods = [f for f in self.foods if not f.expired()]

        if self.powerup and self.powerup.expired():
            self.powerup = None

        if not any(f.type != "poison" for f in self.foods):
            self.spawn_normal_food()

        self.move_accumulator += dt

        interval = 1.0 / self.current_speed()

        while self.move_accumulator >= interval and not self.game_over:
            self.move_accumulator -= interval
            self.move_snake()

    def move_snake(self):
        self.direction = self.next_direction
        hx, hy = self.snake[0]
        new_head = (hx + self.direction[0], hy + self.direction[1])

        if self.border_collision(new_head):
            if self.shield_active:
                self.shield_active = False
                self.active_power = None
                return
            self.game_over = True
            return

        if any(o.position == new_head for o in self.obstacles):
            if self.shield_active:
                self.shield_active = False
                self.active_power = None
                return
            self.game_over = True
            return

        if new_head in self.snake:
            if self.shield_active:
                self.shield_active = False
                self.active_power = None
                return
            self.game_over = True
            return

        self.snake.insert(0, new_head)

        food = self.food_at(new_head)
        if food:
            self.eat_food(food)
        else:
            self.snake.pop()

        if self.powerup and self.powerup.position == new_head:
            self.collect_powerup()

    def border_collision(self, position):
        x, y = position
        return x < 0 or x >= GRID_COLUMNS or y < 0 or y >= GRID_ROWS

    def food_at(self, position):
        for food in self.foods:
            if food.position == position:
                return food
        return None

    def eat_food(self, food):
        self.foods.remove(food)

        if food.type == "poison":
            # Poison shortens by exactly two segments when possible.
            remove_count = min(2, max(0, len(self.snake) - 1))
            for _ in range(remove_count):
                if len(self.snake) > 1:
                    self.snake.pop()

            if len(self.snake) <= 1:
                self.game_over = True
            return

        self.score += food.points
        self.food_eaten += 1
        self.spawn_normal_food()

        if self.food_eaten % 3 == 0:
            self.spawn_poison()

        if self.food_eaten % FOODS_PER_LEVEL == 0:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.speed += SPEED_INCREASE
        self.spawn_obstacles_for_level()

    def collect_powerup(self):
        if not self.powerup:
            return

        power_type = self.powerup.type
        self.powerup = None
        now = pygame.time.get_ticks()

        if power_type == "speed":
            self.active_power = "speed"
            self.power_effect_until = now + POWERUP_EFFECT_DURATION
        elif power_type == "slow":
            self.active_power = "slow"
            self.power_effect_until = now + POWERUP_EFFECT_DURATION
        else:
            self.active_power = "shield"
            self.shield_active = True
            self.power_effect_until = now + POWERUP_EFFECT_DURATION

    def active_power_text(self):
        if not self.active_power:
            return ""

        if self.active_power == "shield":
            return "SHIELD ACTIVE"

        remaining = max(
            0,
            (self.power_effect_until - pygame.time.get_ticks()) / 1000
        )

        if self.active_power == "speed":
            return f"SPEED BOOST {remaining:.1f}s"

        if self.active_power == "slow":
            return f"SLOW MOTION {remaining:.1f}s"

        return ""

    def draw_grid(self, screen):
        if not self.grid_enabled:
            return

        for x in range(GRID_COLUMNS + 1):
            px = GAME_X + x * GRID_SIZE
            pygame.draw.line(
                screen, GRID_COLOR,
                (px, GAME_Y),
                (px, GAME_Y + GAME_HEIGHT)
            )

        for y in range(GRID_ROWS + 1):
            py = GAME_Y + y * GRID_SIZE
            pygame.draw.line(
                screen, GRID_COLOR,
                (GAME_X, py),
                (GAME_X + GAME_WIDTH, py)
            )

    def draw(self, screen):
        pygame.draw.rect(
            screen,
            ARENA_COLOR,
            (GAME_X, GAME_Y, GAME_WIDTH, GAME_HEIGHT)
        )
        self.draw_grid(screen)

        for obstacle in self.obstacles:
            obstacle.draw(screen)

        for food in self.foods:
            food.draw(screen)

        if self.powerup:
            self.powerup.draw(screen)

        for index, segment in enumerate(self.snake):
            x, y = segment
            rect = pygame.Rect(
                GAME_X + x * GRID_SIZE,
                GAME_Y + y * GRID_SIZE,
                GRID_SIZE,
                GRID_SIZE
            )

            color = self.snake_color
            if index == 0:
                color = tuple(min(255, c + 30) for c in color)

            pygame.draw.rect(
                screen, color, rect, border_radius=5
            )
            pygame.draw.rect(
                screen, (20, 20, 20), rect, 1, border_radius=5

            )

        if self.shield_active:
            hx, hy = self.snake[0]
            center = (
                GAME_X + hx * GRID_SIZE + GRID_SIZE // 2,
                GAME_Y + hy * GRID_SIZE + GRID_SIZE // 2
            )
            pygame.draw.circle(
                screen, YELLOW, center, GRID_SIZE // 2 + 5, 2
            )
