
import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 11 - Racer")

# Game clock
clock = pygame.time.Clock()
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (65, 65, 65)
GREEN = (30, 150, 50)
BLUE = (30, 100, 230)
RED = (220, 30, 30)

# Coin colors
BRONZE = (205, 127, 50)
SILVER = (192, 192, 192)
GOLD = (255, 215, 0)

# Fonts
font = pygame.font.SysFont("Arial", 25)
small_font = pygame.font.SysFont("Arial", 20)
big_font = pygame.font.SysFont("Arial", 55)

# Road settings
ROAD_LEFT = 100
ROAD_RIGHT = 500
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

# Player settings
PLAYER_WIDTH = 50
PLAYER_HEIGHT = 90
player_x = WIDTH // 2 - PLAYER_WIDTH // 2
player_y = HEIGHT - 130
player_speed = 7

# Enemy settings
ENEMY_WIDTH = 50
ENEMY_HEIGHT = 90
enemy_speed = 5
enemies = []

# Coin settings
COIN_RADIUS = 14
coins = []

# Different coin types and their values
COIN_TYPES = [
    {"name": "Bronze", "color": BRONZE, "value": 1},
    {"name": "Silver", "color": SILVER, "value": 3},
    {"name": "Gold", "color": GOLD, "value": 5}
]

# Score and difficulty settings
score = 0
difficulty_level = 1
COINS_FOR_SPEED = 5
last_speed_level = 0

# Road animation
line_y = 0

# Game state
running = True
game_over = False

# Event timers
ENEMY_EVENT = pygame.USEREVENT + 1
COIN_EVENT = pygame.USEREVENT + 2

pygame.time.set_timer(ENEMY_EVENT, 1400)
pygame.time.set_timer(COIN_EVENT, 1000)


# Draw the player's car
def draw_player():
    pygame.draw.rect(
        screen,
        BLUE,
        (player_x, player_y, PLAYER_WIDTH, PLAYER_HEIGHT),
        border_radius=8
    )

    # Draw car windows
    pygame.draw.rect(
        screen,
        (150, 220, 255),
        (player_x + 8, player_y + 12, 34, 22),
        border_radius=4
    )

    # Draw car details
    pygame.draw.rect(
        screen,
        BLACK,
        (player_x + 5, player_y + 60, 40, 15),
        border_radius=3
    )


# Draw an enemy car
def draw_enemy(enemy):
    pygame.draw.rect(
        screen,
        RED,
        (enemy["x"], enemy["y"], ENEMY_WIDTH, ENEMY_HEIGHT),
        border_radius=8
    )

    # Draw enemy windows
    pygame.draw.rect(
        screen,
        (180, 220, 255),
        (enemy["x"] + 8, enemy["y"] + 12, 34, 22),
        border_radius=4
    )


# Draw a coin
def draw_coin(coin):
    x = coin["x"]
    y = coin["y"]

    # Draw the outer coin
    pygame.draw.circle(
        screen,
        coin["color"],
        (x, y),
        COIN_RADIUS
    )

    # Draw the inner circle
    pygame.draw.circle(
        screen,
        WHITE,
        (x, y),
        COIN_RADIUS - 5,
        2
    )

    # Display the coin value
    value_text = small_font.render(
        str(coin["value"]),
        True,
        BLACK
    )

    screen.blit(
        value_text,
        value_text.get_rect(center=(x, y))
    )


# Draw the road
def draw_road():
    global line_y

    screen.fill(GREEN)

    # Draw road surface
    pygame.draw.rect(
        screen,
        GRAY,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    # Draw road borders
    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_LEFT, 0),
        (ROAD_LEFT, HEIGHT),
        5
    )

    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_RIGHT, 0),
        (ROAD_RIGHT, HEIGHT),
        5
    )

    # Draw moving road markings
    for y in range(-100, HEIGHT, 100):
        pygame.draw.rect(
            screen,
            WHITE,
            (WIDTH // 2 - 5, y + line_y, 10, 50)
        )

    line_y += enemy_speed

    if line_y >= 100:
        line_y = 0


# Create an enemy car
def create_enemy():
    x = random.randint(
        ROAD_LEFT + 20,
        ROAD_RIGHT - ENEMY_WIDTH - 20
    )

    enemies.append({
        "x": x,
        "y": -ENEMY_HEIGHT
    })


# Generate a random coin
def create_coin():
    # Select a random coin type
    coin_type = random.choice(COIN_TYPES)

    # Generate a random horizontal position
    x = random.randint(
        ROAD_LEFT + COIN_RADIUS + 10,
        ROAD_RIGHT - COIN_RADIUS - 10
    )

    # Add coin information to the list
    coins.append({
        "x": x,
        "y": -COIN_RADIUS,
        "name": coin_type["name"],
        "color": coin_type["color"],
        "value": coin_type["value"]
    })


# Increase enemy speed according to score
def update_difficulty():
    global enemy_speed
    global difficulty_level
    global last_speed_level

    # Calculate how many speed milestones have been reached
    new_level = score // COINS_FOR_SPEED

    # Increase speed when a new milestone is reached
    if new_level > last_speed_level:

        difference = new_level - last_speed_level

        enemy_speed += difference * 2

        difficulty_level = new_level + 1

        last_speed_level = new_level

        # Limit maximum speed
        enemy_speed = min(enemy_speed, 18)


# Draw game information
def draw_information():
    # Display score
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    # Display difficulty level
    level_text = small_font.render(
        f"Level: {difficulty_level}",
        True,
        WHITE
    )

    # Display enemy speed
    speed_text = small_font.render(
        f"Enemy speed: {enemy_speed}",
        True,
        WHITE
    )

    screen.blit(score_text, (WIDTH - 170, 15))
    screen.blit(level_text, (15, 15))
    screen.blit(speed_text, (15, 45))


# Reset all game variables
def reset_game():
    global player_x, enemies, coins
    global score, enemy_speed, difficulty_level
    global last_speed_level, game_over, line_y

    player_x = WIDTH // 2 - PLAYER_WIDTH // 2

    enemies = []
    coins = []

    score = 0
    enemy_speed = 5
    difficulty_level = 1
    last_speed_level = 0

    line_y = 0
    game_over = False


# Display game over screen
def draw_game_over():
    screen.fill(BLACK)

    title = big_font.render(
        "GAME OVER",
        True,
        RED
    )

    final_score = font.render(
        f"Final Score: {score}",
        True,
        WHITE
    )

    restart = font.render(
        "Press R to restart",
        True,
        GOLD
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80))
    )

    screen.blit(
        final_score,
        final_score.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    )

    screen.blit(
        restart,
        restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60))
    )


# Main game loop
while running:

    clock.tick(FPS)

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            # Restart the game
            if game_over and event.key == pygame.K_r:
                reset_game()

        # Generate enemies at regular intervals
        if event.type == ENEMY_EVENT and not game_over:
            create_enemy()

        # Generate coins at regular intervals
        if event.type == COIN_EVENT and not game_over:
            create_coin()

    if not game_over:

        # Read keyboard input
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player inside the road
        player_x = max(
            ROAD_LEFT + 10,
            min(player_x, ROAD_RIGHT - PLAYER_WIDTH - 10)
        )

        # Draw road
        draw_road()

        # Create player collision rectangle
        player_rect = pygame.Rect(
            player_x,
            player_y,
            PLAYER_WIDTH,
            PLAYER_HEIGHT
        )

        # Update enemy cars
        for enemy in enemies[:]:

            enemy["y"] += enemy_speed

            draw_enemy(enemy)

            enemy_rect = pygame.Rect(
                enemy["x"],
                enemy["y"],
                ENEMY_WIDTH,
                ENEMY_HEIGHT
            )

            # Check collision with enemy
            if player_rect.colliderect(enemy_rect):
                game_over = True

            # Remove enemies outside the screen
            if enemy["y"] > HEIGHT:
                enemies.remove(enemy)

        # Update coins
        for coin in coins[:]:

            coin["y"] += enemy_speed

            draw_coin(coin)

            # Create coin collision rectangle
            coin_rect = pygame.Rect(
                coin["x"] - COIN_RADIUS,
                coin["y"] - COIN_RADIUS,
                COIN_RADIUS * 2,
                COIN_RADIUS * 2
            )

            # Check if player collects the coin
            if player_rect.colliderect(coin_rect):

                # Add coin value to score
                score += coin["value"]

                # Remove collected coin
                coins.remove(coin)

                # Update enemy speed
                update_difficulty()

            # Remove coins outside the screen
            elif coin["y"] > HEIGHT + COIN_RADIUS:
                coins.remove(coin)

        # Draw player
        draw_player()

        # Draw score and level
        draw_information()

    else:

        # Show game over screen
        draw_game_over()

    # Update the display
    pygame.display.flip()


# Stop timers and close Pygame
pygame.time.set_timer(ENEMY_EVENT, 0)
pygame.time.set_timer(COIN_EVENT, 0)

pygame.quit()
sys.exit()
