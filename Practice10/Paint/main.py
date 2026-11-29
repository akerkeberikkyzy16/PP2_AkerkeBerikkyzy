
import pygame
import sys

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 1000
HEIGHT = 700
TOOLBAR_HEIGHT = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint Application")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (80, 80, 80)
RED = (255, 0, 0)
GREEN = (0, 180, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 220, 0)
PURPLE = (150, 0, 200)
ORANGE = (255, 140, 0)
PINK = (255, 100, 150)

# Font
font = pygame.font.SysFont("Arial", 20)
small_font = pygame.font.SysFont("Arial", 15)

# Create drawing canvas
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

# Current drawing settings
current_color = BLACK
brush_size = 5
current_tool = "brush"

# Mouse drawing variables
drawing = False
start_pos = None
last_pos = None

# Available colors
colors = [
    BLACK,
    RED,
    GREEN,
    BLUE,
    YELLOW,
    PURPLE,
    ORANGE,
    PINK,
    WHITE
]

# Color button positions
color_buttons = []

for i, color in enumerate(colors):
    rect = pygame.Rect(20 + i * 45, 35, 30, 30)
    color_buttons.append((rect, color))


# Draw toolbar
def draw_toolbar():
    pygame.draw.rect(
        screen,
        GRAY,
        (0, 0, WIDTH, TOOLBAR_HEIGHT)
    )

    # Draw toolbar title
    title = font.render("PAINT APPLICATION", True, BLACK)
    screen.blit(title, (20, 5))

    # Draw color palette
    for rect, color in color_buttons:
        pygame.draw.rect(screen, color, rect)

        # Highlight selected color
        if color == current_color:
            pygame.draw.rect(
                screen,
                DARK_GRAY,
                rect,
                3
            )
        else:
            pygame.draw.rect(
                screen,
                BLACK,
                rect,
                1
            )

    # Draw tool buttons
    tools = [
        ("Brush", "brush"),
        ("Rectangle", "rectangle"),
        ("Circle", "circle"),
        ("Eraser", "eraser")
    ]

    x_position = 450

    for label, tool in tools:

        button = pygame.Rect(
            x_position,
            30,
            110,
            35
        )

        # Highlight active tool
        button_color = (
            YELLOW if current_tool == tool else WHITE
        )

        pygame.draw.rect(
            screen,
            button_color,
            button,
            border_radius=5
        )

        pygame.draw.rect(
            screen,
            BLACK,
            button,
            2,
            border_radius=5
        )

        text = small_font.render(label, True, BLACK)

        screen.blit(
            text,
            text.get_rect(center=button.center)
        )

        x_position += 120

    # Draw clear button
    clear_button = pygame.Rect(930, 30, 60, 35)

    pygame.draw.rect(
        screen,
        RED,
        clear_button,
        border_radius=5
    )

    clear_text = small_font.render("Clear", True, WHITE)

    screen.blit(
        clear_text,
        clear_text.get_rect(center=clear_button.center)
    )

    # Brush size information
    size_text = small_font.render(
        f"Brush size: {brush_size}   (+ / - to change)",
        True,
        BLACK
    )

    screen.blit(size_text, (20, 75))


# Draw a freehand line
def draw_brush(surface, start, end, color, size):
    pygame.draw.line(
        surface,
        color,
        start,
        end,
        size
    )

    # Draw a circle at the end for smooth lines
    pygame.draw.circle(
        surface,
        color,
        end,
        max(1, size // 2)
    )


# Draw rectangle
def draw_rectangle(surface, start, end, color, size):
    rect = pygame.Rect(
        start[0],
        start[1],
        end[0] - start[0],
        end[1] - start[1]
    )

    # Normalize rectangle to support every direction
    rect.normalize()

    if rect.width > 0 and rect.height > 0:
        pygame.draw.rect(
            surface,
            color,
            rect,
            size
        )


# Draw circle
def draw_circle(surface, start, end, color, size):
    # Calculate the center of the circle
    center_x = (start[0] + end[0]) // 2
    center_y = (start[1] + end[1]) // 2

    # Calculate radius using mouse movement
    radius = int(
        ((end[0] - start[0]) ** 2 +
         (end[1] - start[1]) ** 2) ** 0.5 / 2
    )

    if radius > 0:
        pygame.draw.circle(
            surface,
            color,
            (center_x, center_y),
            radius,
            size
        )


# Clear canvas
def clear_canvas():
    canvas.fill(WHITE)


# Main loop
running = True

while running:

    clock.tick(60)

    # Get mouse position
    mouse_pos = pygame.mouse.get_pos()

    # Display canvas and toolbar
    screen.fill(WHITE)

    screen.blit(canvas, (0, TOOLBAR_HEIGHT))

    draw_toolbar()

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Keyboard controls
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            # Increase brush size
            if event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                brush_size = min(brush_size + 2, 50)

            # Decrease brush size
            if event.key == pygame.K_MINUS:
                brush_size = max(brush_size - 2, 2)

        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                x, y = event.pos

                # Check if mouse is inside toolbar
                if y < TOOLBAR_HEIGHT:

                    # Check color selection
                    for rect, color in color_buttons:

                        if rect.collidepoint(event.pos):
                            current_color = color

                    # Check tool buttons
                    tools = [
                        ("brush", pygame.Rect(450, 30, 110, 35)),
                        ("rectangle", pygame.Rect(570, 30, 110, 35)),
                        ("circle", pygame.Rect(690, 30, 110, 35)),
                        ("eraser", pygame.Rect(810, 30, 110, 35))
                    ]

                    for tool, rect in tools:

                        if rect.collidepoint(event.pos):
                            current_tool = tool

                    # Clear canvas button
                    clear_button = pygame.Rect(930, 30, 60, 35)

                    if clear_button.collidepoint(event.pos):
                        clear_canvas()

                else:

                    # Start drawing on canvas
                    drawing = True

                    start_pos = (
                        x,
                        y - TOOLBAR_HEIGHT
                    )

                    last_pos = start_pos

        # Mouse button released
        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1 and drawing:

                x, y = event.pos

                end_pos = (
                    x,
                    max(0, min(y - TOOLBAR_HEIGHT, HEIGHT - TOOLBAR_HEIGHT - 1))
                )

                # Draw final shape
                if current_tool == "rectangle":

                    draw_rectangle(
                        canvas,
                        start_pos,
                        end_pos,
                        current_color,
                        brush_size
                    )

                elif current_tool == "circle":

                    draw_circle(
                        canvas,
                        start_pos,
                        end_pos,
                        current_color,
                        brush_size
                    )

                drawing = False
                start_pos = None
                last_pos = None

    # Handle continuous mouse drawing
    if drawing and pygame.mouse.get_pressed()[0]:

        x, y = pygame.mouse.get_pos()

        if y >= TOOLBAR_HEIGHT:

            current_pos = (
                x,
                y - TOOLBAR_HEIGHT
            )

            if current_tool == "brush":

                draw_brush(
                    canvas,
                    last_pos,
                    current_pos,
                    current_color,
                    brush_size
                )

                last_pos = current_pos

            elif current_tool == "eraser":

                draw_brush(
                    canvas,
                    last_pos,
                    current_pos,
                    WHITE,
                    brush_size * 3
                )

                last_pos = current_pos

    # Draw temporary rectangle while dragging
    if drawing and current_tool == "rectangle":

        x, y = pygame.mouse.get_pos()

        if y >= TOOLBAR_HEIGHT:

            preview_pos = (x, y - TOOLBAR_HEIGHT)

            preview = canvas.copy()

            draw_rectangle(
                preview,
                start_pos,
                preview_pos,
                current_color,
                brush_size
            )

            screen.blit(preview, (0, TOOLBAR_HEIGHT))

    # Draw temporary circle while dragging
    if drawing and current_tool == "circle":

        x, y = pygame.mouse.get_pos()

        if y >= TOOLBAR_HEIGHT:

            preview_pos = (x, y - TOOLBAR_HEIGHT)

            preview = canvas.copy()

            draw_circle(
                preview,
                start_pos,
                preview_pos,
                current_color,
                brush_size
            )

            screen.blit(preview, (0, TOOLBAR_HEIGHT))

    # Update display
    pygame.display.flip()


# Close Pygame
pygame.quit()
sys.exit()
