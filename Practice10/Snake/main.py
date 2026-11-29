
import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 600
CELL_SIZE = 20

# Calculate the number of cells
COLS = WIDTH // CELL_SIZE
ROWS = HEIGHT // CELL_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

# Game clock
clock = pygame.time.Clock()

# Colors
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 130, 0)
RED = (230, 40, 40)
GRAY = (50, 50, 50)
YELLOW = (255, 220, 0)

# Fonts
font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 55)

# Initial game settings
INITIAL_SPEED = 8
LEVEL_UP_FOOD = 3

# Snake settings
snake = []
direction = (1, 0)
next_direction = (1, 0)

# Food position
food = None

# Score and level
score = 0
level = 1
food_eaten = 0
speed = INITIAL_SPEED

# Game state
game_over = False
running = True


# Generate a random food position
def generate_food():
    # Create all possible positions inside the playing area
    available_positions = []

    for x in range(COLS):
        for y in range(ROWS):
            position = (x, y)

            # Food cannot appear inside the snake
            if position not in snake:
                available_positions.append(position)

    # Return a random free position
    if available_positions:
        return random.choice(available_positions)

    return None


# Reset the game
def reset_game():
    global snake, direction, next_direction
    global food, score, level, food_eaten
    global speed, game_over

    # Create the initial snake
    snake = [
        (COLS // 2, ROWS // 2),
        (COLS // 2 - 1, ROWS // 2),
        (COLS // 2 - 2, ROWS // 2)
    ]

    direction = (1, 0)
    next_direction = (1, 0)

    score = 0
    level = 1
    food_eaten = 0
    speed = INITIAL_SPEED

    game_over = False

    food = generate_food()


# Draw the playing field
def draw_grid():
    screen.fill(BLACK)

    # Draw vertical and horizontal grid lines
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(
            screen, GRAY,
            (x, 0), (x, HEIGHT)
        )

    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(
            screen, GRAY,
            (0, y), (WIDTH, y)
        )


# Draw the snake
def draw_snake():
    for index, segment in enumerate(snake):

        x = segment[0] * CELL_SIZE
        y = segment[1] * CELL_SIZE

        # Use a darker green for the snake's head
        color = DARK_GREEN if index == 0 else GREEN

        pygame.draw.rect(
            screen,
            color,
            (x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2),
            border_radius=5
        )


# Draw the food
def draw_food():
    if food is not None:

        x = food[0] * CELL_SIZE
        y = food[1] * CELL_SIZE

        pygame.draw.circle(
            screen,
            RED,
            (x + CELL_SIZE // 2, y + CELL_SIZE // 2),
            CELL_SIZE // 2 - 2
        )


# Draw score and level
def draw_information():
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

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


# Check whether the snake hits a wall
def check_wall_collision(head):
    x, y = head

    return (
        x < 0 or
        x >= COLS or
        y < 0 or
        y >= ROWS
    )


# Check whether the snake hits itself
def check_self_collision(head, growing):
    # When the snake is not growing, its tail moves away
    body = snake if growing else snake[:-1]

    return head in body


# Move the snake
def move_snake():
    global snake, food
    global score, level, food_eaten, speed
    global game_over, direction

    # Calculate the new head position
    head_x = snake[0][0] + direction[0]
    head_y = snake[0][1] + direction[1]

    new_head = (head_x, head_y)

    # Check if food is being eaten
    growing = new_head == food

    # Check wall collision
    if check_wall_collision(new_head):
        game_over = True
        return

    # Check collision with the snake's body
    if check_self_collision(new_head, growing):
        game_over = True
        return

    # Add the new head
    snake.insert(0, new_head)

    # If food is eaten
    if growing:

        score += 10
        food_eaten += 1

        # Increase level after every 3 foods
        if food_eaten >= LEVEL_UP_FOOD:

            level += 1
            food_eaten = 0

            # Increase the movement speed
            speed += 2

        # Generate new food
        food = generate_food()

        # The board is full
        if food is None:
            game_over = True

    else:
        # Remove the last segment if food was not eaten
        snake.pop()


# Draw the game over screen
def draw_game_over():
    screen.fill(BLACK)

    title = big_font.render(
        "GAME OVER",
        True,
        RED
    )

    score_text = font.render(
        f"Final Score: {score}",
        True,
        WHITE
    )

    level_text = font.render(
        f"Reached Level: {level}",
        True,
        YELLOW
    )

    restart_text = font.render(
        "Press R to restart",
        True,
        GREEN
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
    )

    screen.blit(
        score_text,
        score_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
    )

    screen.blit(
        level_text,
        level_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20))
    )

    screen.blit(
        restart_text,
        restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 90))
    )


# Initialize the game
reset_game()

# Main game loop
while running:

    # Control the game speed
    clock.tick(speed)

    # Handle events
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

    # Update game
    if not game_over:

        # Apply the selected direction
        direction = next_direction

        # Move the snake
        move_snake()

        # Draw everything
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
