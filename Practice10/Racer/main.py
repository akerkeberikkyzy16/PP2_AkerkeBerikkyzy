
import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game")

# Game clock
clock = pygame.time.Clock()
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (70, 70, 70)
DARK_GRAY = (45, 45, 45)
GREEN = (30, 150, 50)
RED = (220, 30, 30)
BLUE = (30, 100, 230)
YELLOW = (255, 220, 0)

# Fonts
font = pygame.font.SysFont("Arial", 30)
big_font = pygame.font.SysFont("Arial", 55)

# Road settings
ROAD_LEFT = 100
ROAD_RIGHT = 500
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

# Player settings
player_width = 50
player_height = 90
player_x = WIDTH // 2 - player_width // 2
player_y = HEIGHT - 130
player_speed = 7

# Enemy settings
enemy_width = 50
enemy_height = 90
enemy_speed = 5
enemies = []

# Coin settings
coin_radius = 13
coin_speed = 5
coins = []
coin_score = 0

# Road animation
line_y = 0

# Game state
running = True
game_over = False


# Draw the player's car
def draw_player():
    pygame.draw.rect(
        screen, BLUE,
        (player_x, player_y, player_width, player_height),
        border_radius=8
    )

    # Draw windows
    pygame.draw.rect(
        screen, (150, 220, 255),
        (player_x + 8, player_y + 12, 34, 22),
        border_radius=4
    )

    # Draw car details
    pygame.draw.rect(
        screen, BLACK,
        (player_x + 5, player_y + 60, 40, 15),
        border_radius=3
    )


# Draw an enemy car
def draw_enemy(enemy):
    pygame.draw.rect(
        screen, RED,
        (enemy["x"], enemy["y"], enemy_width, enemy_height),
        border_radius=8
    )

    # Enemy car window
    pygame.draw.rect(
        screen, (180, 220, 255),
        (enemy["x"] + 8, enemy["y"] + 12, 34, 22),
        border_radius=4
    )


# Draw a coin
def draw_coin(coin):
    pygame.draw.circle(
        screen, YELLOW,
        (coin["x"], coin["y"]),
        coin_radius
    )

    pygame.draw.circle(
        screen, (255, 255, 180),
        (coin["x"], coin["y"]),
        coin_radius - 5
    )


# Draw the road and its moving lines
def draw_road():
    global line_y

    screen.fill(GREEN)

    # Draw road
    pygame.draw.rect(
        screen, GRAY,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    # Draw road borders
    pygame.draw.line(
        screen, WHITE,
        (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 5
    )

    pygame.draw.line(
        screen, WHITE,
        (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 5
    )

    # Draw moving road lines
    for y in range(-100, HEIGHT, 100):
        pygame.draw.rect(
            screen, WHITE,
            (WIDTH // 2 - 5, y + line_y, 10, 50)
        )

    line_y += enemy_speed

    if line_y >= 100:
        line_y = 0


# Create a new enemy car
def create_enemy():
    x = random.randint(
        ROAD_LEFT + 20,
        ROAD_RIGHT - enemy_width - 20
    )

    enemies.append({
        "x": x,
        "y": -enemy_height
    })


# Create a new coin
def create_coin():
    x = random.randint(
        ROAD_LEFT + coin_radius + 10,
        ROAD_RIGHT - coin_radius - 10
    )

    y = random.randint(-150, -30)

    coins.append({
        "x": x,
        "y": y
    })


# Display the coin counter
def draw_score():
    score_text = font.render(
        f"Coins: {coin_score}",
        True,
        WHITE
    )

    screen.blit(
        score_text,
        (WIDTH - score_text.get_width() - 15, 15)
    )


# Reset the game
def reset_game():
    global player_x, enemies, coins, coin_score
    global enemy_speed, coin_speed, game_over

    player_x = WIDTH // 2 - player_width // 2
    enemies = []
    coins = []
    coin_score = 0
    enemy_speed = 5
    coin_speed = 5
    game_over = False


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

            if game_over and event.key == pygame.K_r:
                reset_game()

    if not game_over:

        # Get keyboard input
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player inside the road
        player_x = max(
            ROAD_LEFT + 10,
            min(player_x, ROAD_RIGHT - player_width - 10)
        )

        # Draw road
        draw_road()

        # Randomly create enemy cars
        if random.randint(1, 50) == 1:
            create_enemy()

        # Randomly create coins
        if random.randint(1, 40) == 1:
            create_coin()

        # Player collision rectangle
        player_rect = pygame.Rect(
            player_x, player_y,
            player_width, player_height
        )

        # Update and draw enemies
        for enemy in enemies[:]:

            enemy["y"] += enemy_speed

            draw_enemy(enemy)

            enemy_rect = pygame.Rect(
                enemy["x"], enemy["y"],
                enemy_width, enemy_height
            )

            # Check collision with enemy car
            if player_rect.colliderect(enemy_rect):
                game_over = True

            # Remove enemies outside the screen
            if enemy["y"] > HEIGHT:
                enemies.remove(enemy)

        # Update and draw coins
        for coin in coins[:]:

            coin["y"] += coin_speed

            draw_coin(coin)

            # Check collision with player
            distance = pygame.Vector2(
                player_x + player_width // 2,
                player_y + player_height // 2
            ).distance_to(
                (coin["x"], coin["y"])
            )

            if distance < coin_radius + 30:
                coin_score += 1
                coins.remove(coin)

            # Remove coins outside the screen
            elif coin["y"] > HEIGHT + coin_radius:
                coins.remove(coin)

        # Draw player
        draw_player()

        # Draw coin counter
        draw_score()

    else:

        # Game over screen
        screen.fill(BLACK)

        game_over_text = big_font.render(
            "GAME OVER",
            True,
            RED
        )

        final_score = font.render(
            f"Coins collected: {coin_score}",
            True,
            WHITE
        )

        restart_text = font.render(
            "Press R to restart",
            True,
            YELLOW
        )

        screen.blit(
            game_over_text,
            game_over_text.get_rect(
                center=(WIDTH // 2, HEIGHT // 2 - 80)
            )
        )

        screen.blit(
            final_score,
            final_score.get_rect(
                center=(WIDTH // 2, HEIGHT // 2)
            )
        )

        screen.blit(
            restart_text,
            restart_text.get_rect(
                center=(WIDTH // 2, HEIGHT // 2 + 60)
            )
        )

    # Update the display
    pygame.display.flip()


# Close Pygame
pygame.quit()
sys.exit()
