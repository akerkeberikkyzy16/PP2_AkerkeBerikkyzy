
import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 650
CELL_SIZE = 20

COLS = WIDTH // CELL_SIZE
ROWS = (HEIGHT - 50) // CELL_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 11 - Snake")

clock = pygame.time.Clock()

# Colors
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 120, 0)
RED = (230, 40, 40)
GRAY = (50, 50, 50)
YELLOW = (255, 220, 0)
BRONZE = (205, 127, 50)
SILVER = (192, 192, 192)
GOLD = (255, 215, 0)

# Fonts
font = pygame.font.SysFont("Arial", 23)
small_font = pygame.font.SysFont("Arial", 17)
big_font = pygame.font.SysFont("Arial", 50)

# Game settings
INITIAL_SPEED = 8
LEVEL_UP_FOOD = 3
FOOD_LIFETIME = 5000

# Different food types and their values
FOOD_TYPES = [
    {
        "name": "Bronze",
        "color": BRONZE,
        "value": 1
    },
    {
        "name": "Silver",
        "color": SILVER,
        "value": 3
    },
    {
        "name": "Gold",
        "color": GOLD,
        "value": 5
    }
]

# Snake variables
snake = []
direction = (1, 0)
next_direction = (1, 0)

# Food variables
food = None
food_spawn_time = 0

# Score and level variables
score = 0
level = 1
food_eaten = 0
speed = INITIAL_SPEED

# Game state
game_over = False
running = True

# Movement timer
last_move_time = 0


# Generate food in a random free position
def generate_food():
    # Find all positions that are not occupied by the snake
    available_positions = []

    for x in range(COLS):
        for y in range(ROWS):
            position = (x, y)

            if position not in snake:
                available_positions.append(position)

    # Return None if there are no free positions
    if not available_positions:
        return None

    # Select a random position
    position = random.choice(available_positions)

    # Select a random food type
    food_type = random.choice(FOOD_TYPES)

    # Save food information
    return {
        "position": position,
        "name": food_type["name"],
        "color": food_type["color"],
        "value": food_type["value"]
    }


# Create new food and start its timer
def spawn_food():
    global food, food_spawn_time

    food = generate_food()
    food_spawn_time = pygame.time.get_ticks()


# Reset the game
def reset_game():
    global snake, direction, next_direction
    global score, level, food_eaten, speed
    global game_over, last_move_time

    # Create the initial snake
    snake = [
        (COLS // 2, ROWS // 2),
        (COLS // 2 - 1, ROWS // 2),
        (COLS // 2 - 2, ROWS // 2)
    ]

    # Set initial direction
    direction = (1, 0)
    next_direction = (1, 0)

    # Reset score and level
    score = 0
    level = 1
    food_eaten = 0
    speed = INITIAL_SPEED

    game_over = False
    last_move_time = pygame.time.get_ticks()

    # Generate the first food
    spawn_food()


# Draw the playing field
def draw_grid():
    screen.fill(BLACK)

    # Draw vertical grid lines
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(
            screen,
            GRAY,
            (x, 50),
            (x, HEIGHT)
        )

    # Draw horizontal grid lines
    for y in range(50, HEIGHT, CELL_SIZE):
        pygame.draw.line(
            screen,
            GRAY,
            (0, y),
            (WIDTH, y)
        )


# Draw the snake
def draw_snake():
    for index, segment in enumerate(snake):

        x = segment[0] * CELL_SIZE
        y = 50 + segment[1] * CELL_SIZE

        # Use a darker color for the head
        color = DARK_GREEN if index == 0 else GREEN

        pygame.draw.rect(
            screen,
            color,
            (
                x + 1,
                y + 1,
                CELL_SIZE - 2,
                CELL_SIZE - 2
            ),
            border_radius=5
        )


# Draw food on the screen
def draw_food():
    if food is None:
        return

    x, y = food["position"]

    center = (
        x * CELL_SIZE + CELL_SIZE // 2,
        50 + y * CELL_SIZE + CELL_SIZE // 2
    )

    # Draw food using its selected color
    pygame.draw.circle(
        screen,
        food["color"],
        center,
        CELL_SIZE // 2 - 2
    )

    # Display food value
    value_text = small_font.render(
        str(food["value"]),
        True,
        BLACK
    )

    screen.blit(
        value_text,
        value_text.get_rect(center=center)
    )


# Draw score, level and food timer
def draw_information():
    # Display score
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    # Display current level
    level_text = font.render(
        f"Level: {level}",
        True,
        YELLOW
    )

    screen.blit(score_text, (10, 10))

    screen.blit(
        level_text,
        (WIDTH - level_text.get_width() - 10, 10)
    )

    # Calculate remaining food time
    if food is not None:

        elapsed_time = pygame.time.get_ticks() - food_spawn_time

        remaining_time = max(
            0,
            (FOOD_LIFETIME - elapsed_time) / 1000
        )

        timer_text = small_font.render(
            f"Food disappears in: {remaining_time:.1f}s",
            True,
            WHITE
        )

        screen.blit(
            timer_text,
            (WIDTH // 2 - timer_text.get_width() // 2, 30)
        )


# Check wall collision
def check_wall_collision(head):
    x, y = head

    return (
        x < 0 or
        x >= COLS or
        y < 0 or
        y >= ROWS
    )


# Check collision with the snake's body
def check_self_collision(head, growing):
    # The tail moves away if the snake is not growing
    body = snake if growing else snake[:-1]

    return head in body


# Move the snake
def move_snake():
    global snake, score, food_eaten
    global level, speed, game_over

    # Calculate the new head position
    head_x = snake[0][0] + direction[0]
    head_y = snake[0][1] + direction[1]

    new_head = (head_x, head_y)

    # Check whether the snake eats food
    growing = (
        food is not None and
        new_head == food["position"]
    )

    # Check collision with walls
    if check_wall_collision(new_head):
        game_over = True
        return

    # Check collision with the snake's body
    if check_self_collision(new_head, growing):
        game_over = True
        return

    # Add a new head
    snake.insert(0, new_head)

    if growing:

        # Add the food value to the score
        score += food["value"]

        # Increase the number of eaten foods
        food_eaten += 1

        # Increase level after every three foods
        if food_eaten >= LEVEL_UP_FOOD:

            level += 1
            food_eaten = 0

            # Increase snake speed
            speed += 2

        # Generate new food with a new timer
        spawn_food()

    else:

        # Remove the tail if food was not eaten
        snake.pop()


# Check whether food has expired
def check_food_timer():
    global food

    if food is None:
        return

    current_time = pygame.time.get_ticks()

    # Calculate how long the food has existed
    elapsed_time = current_time - food_spawn_time

    # Remove food after five seconds
    if elapsed_time >= FOOD_LIFETIME:

        # Generate another food with a fresh timer
        spawn_food()


# Draw game over screen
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

    final_level = font.render(
        f"Reached Level: {level}",
        True,
        YELLOW
    )

    restart = font.render(
        "Press R to restart",
        True,
        GREEN
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 - 90)
        )
    )

    screen.blit(
        final_score,
        final_score.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 - 20)
        )
    )

    screen.blit(
        final_level,
        final_level.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 25)
        )
    )

    screen.blit(
        restart,
        restart.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 90)
        )
    )


# Initialize the game
reset_game()


# Main game loop
while running:

    # Limit the frame rate
    clock.tick(60)

    # Handle Pygame events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Exit the game
            if event.key == pygame.K_ESCAPE:
                running = False

            # Restart after game over
            if game_over and event.key == pygame.K_r:
                reset_game()

            # Control snake direction
            if not game_over:

                if event.key == pygame.K_UP:

                    if direction != (0, 1):
                        next_direction = (0, -1)

                elif event.key == pygame.K_DOWN:

                    if direction != (0, -1):
                        next_direction = (0, 1)

                elif event.key == pygame.K_LEFT:

                    if direction != (1, 0):
                        next_direction = (-1, 0)

                elif event.key == pygame.K_RIGHT:

                    if direction != (-1, 0):
                        next_direction = (1, 0)

    # Update the game while it is active
    if not game_over:

        current_time = pygame.time.get_ticks()

        # Check whether the food timer has expired
        check_food_timer()

        # Move the snake according to its speed
        movement_interval = 1000 / speed

        if current_time - last_move_time >= movement_interval:

            # Apply the selected direction
            direction = next_direction

            # Move the snake
            move_snake()

            last_move_time = current_time

        # Draw all game elements
        draw_grid()
        draw_food()
        draw_snake()
        draw_information()

    else:

        # Display game over screen
        draw_game_over()

    # Update the display
    pygame.display.flip()


# Close Pygame
pygame.quit()
sys.exit()
