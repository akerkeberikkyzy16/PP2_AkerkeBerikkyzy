
import pygame
import os
from clock import get_current_time, calculate_angles


# Initialize pygame
pygame.init()


# Screen settings
WIDTH = 900
HEIGHT = 900

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mickey's Clock")

clock = pygame.time.Clock()


# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


# Get current directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "images")


# Load hand images
right_hand = pygame.image.load(
    os.path.join(IMAGE_DIR, "right_hand.png")
).convert_alpha()

left_hand = pygame.image.load(
    os.path.join(IMAGE_DIR, "left_hand.png")
).convert_alpha()


# Resize images
HAND_SIZE = (350, 350)

right_hand = pygame.transform.smoothscale(
    right_hand, HAND_SIZE
)

left_hand = pygame.transform.smoothscale(
    left_hand, HAND_SIZE
)


# Clock center
center_x = WIDTH // 2
center_y = HEIGHT // 2


# Main loop
running = True

while running:

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False


    # Get current time
    current_time = get_current_time()

    hour, minute, second = current_time


    # Calculate rotation angles
    minutes_angle, seconds_angle = calculate_angles(
        minute, second
    )


    # Rotate both hands
    rotated_right = pygame.transform.rotate(
        right_hand, -minutes_angle
    )

    rotated_left = pygame.transform.rotate(
        left_hand, -seconds_angle
    )


    # Get rectangles
    right_rect = rotated_right.get_rect(
        center=(center_x, center_y)
    )

    left_rect = rotated_left.get_rect(
        center=(center_x, center_y)
    )


    # Clear screen
    screen.fill(WHITE)


    # Draw hands
    screen.blit(rotated_right, right_rect)

    screen.blit(rotated_left, left_rect)


    # Display current time
    font = pygame.font.SysFont("Arial", 35)

    time_text = font.render(
        f"{hour:02d}:{minute:02d}:{second:02d}",
        True,
        BLACK
    )

    time_rect = time_text.get_rect(
        center=(center_x, HEIGHT - 70)
    )

    screen.blit(time_text, time_rect)


    # Update display
    pygame.display.flip()


    # Control FPS
    clock.tick(30)


# Quit pygame
pygame.quit()
