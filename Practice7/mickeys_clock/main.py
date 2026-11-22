
import pygame
import os
from clock import get_current_time, calculate_angles

pygame.init()

WIDTH = 900
HEIGHT = 900

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mickey's Clock")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "images")

# Load clock background
clock_face = pygame.image.load(
    os.path.join(IMAGE_DIR, "clock_face.png")
).convert_alpha()

# Load clock hands
right_hand = pygame.image.load(
    os.path.join(IMAGE_DIR, "right_hand.png")
).convert_alpha()

left_hand = pygame.image.load(
    os.path.join(IMAGE_DIR, "left_hand.png")
).convert_alpha()

# Resize images
FACE_SIZE = (1200, 700)
HAND_SIZE = (150, 150)

clock_face = pygame.transform.smoothscale(
    clock_face, FACE_SIZE
)

right_hand = pygame.transform.smoothscale(
    right_hand, HAND_SIZE
)

left_hand = pygame.transform.smoothscale(
    left_hand, HAND_SIZE
)

# Clock center
center_x = WIDTH // 2
center_y = HEIGHT // 2

running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    hour, minute, second = get_current_time()

    minutes_angle, seconds_angle = calculate_angles(
        minute, second
    )

    rotated_right = pygame.transform.rotate(
        right_hand, -minutes_angle
    )

    rotated_left = pygame.transform.rotate(
        left_hand, -seconds_angle
    )

    face_rect = clock_face.get_rect(
        center=(center_x, center_y)
    )

    right_rect = rotated_right.get_rect(
        center=(center_x, center_y)
    )

    left_rect = rotated_left.get_rect(
        center=(center_x, center_y)
    )

    screen.fill(WHITE)

    # Draw clock background first
    screen.blit(clock_face, face_rect)

    # Draw moving hands
    screen.blit(rotated_right, right_rect)
    screen.blit(rotated_left, left_rect)

    # Display digital time
    font = pygame.font.SysFont("Arial", 35)

    time_text = font.render(
        f"{hour:02d}:{minute:02d}:{second:02d}",
        True,
        BLACK
    )

    time_rect = time_text.get_rect(
        center=(center_x, HEIGHT - 35)
    )

    screen.blit(time_text, time_rect)

    pygame.display.flip()

    clock.tick(30)

pygame.quit()
