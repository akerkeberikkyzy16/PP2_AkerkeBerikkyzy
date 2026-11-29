
import pygame
import math
import sys

pygame.init()

# Window settings
WIDTH = 1200
HEIGHT = 750
TOOLBAR_HEIGHT = 150
CANVAS_HEIGHT = HEIGHT - TOOLBAR_HEIGHT

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 11 - Paint")

clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("Arial", 20)
small_font = pygame.font.SysFont("Arial", 16)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (210, 210, 210)
DARK_GRAY = (80, 80, 80)
RED = (255, 0, 0)
GREEN = (0, 180, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 220, 0)
PURPLE = (150, 0, 200)
ORANGE = (255, 140, 0)
PINK = (255, 100, 160)
CYAN = (0, 190, 200)

# Available colors
colors = [
    BLACK, RED, GREEN, BLUE,
    YELLOW, PURPLE, ORANGE, PINK, CYAN
]

# Available drawing tools
tools = [
    "Brush",
    "Rectangle",
    "Circle",
    "Eraser",
    "Square",
    "Right Tri",
    "Equilateral",
    "Rhombus"
]

# Current drawing settings
current_color = BLACK
current_tool = "Brush"
brush_size = 5

# Drawing canvas
canvas = pygame.Surface((WIDTH, CANVAS_HEIGHT))
canvas.fill(WHITE)

# Mouse drawing variables
drawing = False
start_pos = None
last_pos = None

# Toolbar layout
color_buttons = []
for i, color in enumerate(colors):
    rect = pygame.Rect(20 + i * 45, 35, 32, 32)
    color_buttons.append((rect, color))

tool_buttons = []
for i, tool in enumerate(tools):
    rect = pygame.Rect(20 + i * 140, 90, 125, 40)
    tool_buttons.append((rect, tool))

clear_button = pygame.Rect(1080, 90, 100, 40)


def draw_text(surface, text, x, y, color=BLACK, selected=False):
    """Draw a text label."""
    rendered = font.render(text, True, color)
    surface.blit(rendered, (x, y))


def get_canvas_position(mouse_pos):
    """Convert screen coordinates into canvas coordinates."""
    x, y = mouse_pos
    return x, y - TOOLBAR_HEIGHT


def clamp_to_canvas(pos):
    """Keep drawing coordinates inside the canvas."""
    x, y = pos
    x = max(0, min(WIDTH - 1, x))
    y = max(0, min(CANVAS_HEIGHT - 1, y))
    return x, y


def draw_shape(surface, tool, start, end, color, size):
    """Draw one of the geometric shapes."""

    x1, y1 = start
    x2, y2 = end

    # Rectangle
    if tool == "Rectangle":
        rect = pygame.Rect(x1, y1, x2 - x1, y2 - y1)
        rect.normalize()
        if rect.width > 0 and rect.height > 0:
            pygame.draw.rect(surface, color, rect, size)

    # Square
    elif tool == "Square":
        dx = x2 - x1
        dy = y2 - y1
        side = max(abs(dx), abs(dy))

        # Preserve the drag direction
        x_sign = 1 if dx >= 0 else -1
        y_sign = 1 if dy >= 0 else -1

        end_x = x1 + side * x_sign
        end_y = y1 + side * y_sign

        rect = pygame.Rect(x1, y1, end_x - x1, end_y - y1)
        rect.normalize()

        if rect.width > 0 and rect.height > 0:
            pygame.draw.rect(surface, color, rect, size)

    # Circle
    elif tool == "Circle":
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        radius = int(math.sqrt(
            (x2 - x1) ** 2 + (y2 - y1) ** 2
        ) / 2)

        if radius > 0:
            pygame.draw.circle(
                surface, color,
                (center_x, center_y),
                radius, size
            )

    # Right triangle
    elif tool == "Right Tri":
        left = min(x1, x2)
        right = max(x1, x2)
        top = min(y1, y2)
        bottom = max(y1, y2)

        points = [
            (left, top),
            (right, top),
            (right, bottom)
        ]

        if left != right and top != bottom:
            pygame.draw.polygon(surface, color, points, size)

    # Equilateral triangle
    elif tool == "Equilateral":
        left = min(x1, x2)
        right = max(x1, x2)
        top = min(y1, y2)
        bottom = max(y1, y2)

        available_width = right - left
        available_height = bottom - top

        # Calculate a side length that fits the drawing area
        side = min(
            available_width,
            available_height * 2 / math.sqrt(3)
        )

        if side > 0:
            triangle_height = side * math.sqrt(3) / 2
            center_x = (left + right) / 2

            points = [
                (int(center_x), int(bottom - triangle_height)),
                (int(center_x - side / 2), bottom),
                (int(center_x + side / 2), bottom)
            ]

            pygame.draw.polygon(surface, color, points, size)

    # Rhombus
    elif tool == "Rhombus":
        left = min(x1, x2)
        right = max(x1, x2)
        top = min(y1, y2)
        bottom = max(y1, y2)

        center_x = (left + right) // 2
        center_y = (top + bottom) // 2

        points = [
            (center_x, top),
            (right, center_y),
            (center_x, bottom),
            (left, center_y)
        ]

        if left != right and top != bottom:
            pygame.draw.polygon(surface, color, points, size)


def draw_toolbar():
    """Draw the toolbar, color palette and tool buttons."""

    pygame.draw.rect(screen, GRAY, (0, 0, WIDTH, TOOLBAR_HEIGHT))
    pygame.draw.line(
        screen, DARK_GRAY,
        (0, TOOLBAR_HEIGHT),
        (WIDTH, TOOLBAR_HEIGHT), 3
    )

    # Color palette
    draw_text(screen, "Colors:", 20, 8)

    for rect, color in color_buttons:
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, BLACK, rect, 2)

        # Highlight the selected color
        if color == current_color:
            pygame.draw.rect(
                screen, WHITE,
                rect.inflate(6, 6), 2
            )

    # Tool buttons
    draw_text(screen, "Tools:", 20, 65)

    for rect, tool in tool_buttons:
        button_color = WHITE

        if tool == current_tool:
            button_color = (170, 210, 255)

        pygame.draw.rect(screen, button_color, rect)
        pygame.draw.rect(screen, BLACK, rect, 2)

        text = small_font.render(tool, True, BLACK)
        text_rect = text.get_rect(center=rect.center)
        screen.blit(text, text_rect)

    # Clear canvas button
    pygame.draw.rect(screen, (255, 180, 180), clear_button)
    pygame.draw.rect(screen, BLACK, clear_button, 2)

    clear_text = small_font.render("Clear", True, BLACK)
    screen.blit(clear_text, clear_text.get_rect(center=clear_button.center))

    # Brush size information
    size_text = small_font.render(
        f"Brush size: {brush_size}   (+ / - to change)",
        True, BLACK
    )
    screen.blit(size_text, (20, 130))


def handle_toolbar_click(pos):
    """Check whether the user clicked a toolbar button."""
    global current_color, current_tool

    # Check color buttons
    for rect, color in color_buttons:
        if rect.collidepoint(pos):
            current_color = color
            return True

    # Check tool buttons
    for rect, tool in tool_buttons:
        if rect.collidepoint(pos):
            current_tool = tool
            return True

    # Clear canvas
    if clear_button.collidepoint(pos):
        canvas.fill(WHITE)
        return True

    return False


def draw_on_canvas(pos):
    """Draw freehand lines or erase on the canvas."""
    global last_pos

    canvas_pos = clamp_to_canvas(get_canvas_position(pos))

    if last_pos is not None:
        if current_tool == "Brush":
            pygame.draw.line(
                canvas, current_color,
                last_pos, canvas_pos,
                brush_size
            )

        elif current_tool == "Eraser":
            pygame.draw.line(
                canvas, WHITE,
                last_pos, canvas_pos,
                brush_size * 3
            )

    else:
        if current_tool == "Brush":
            pygame.draw.circle(
                canvas, current_color,
                canvas_pos, max(1, brush_size // 2)
            )

        elif current_tool == "Eraser":
            pygame.draw.circle(
                canvas, WHITE,
                canvas_pos, max(1, brush_size * 3 // 2)
            )

    last_pos = canvas_pos


# Main game loop
running = True

while running:
    clock.tick(60)

    for event in pygame.event.get():

        # Close the application
        if event.type == pygame.QUIT:
            running = False

        # Keyboard controls
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                brush_size = min(50, brush_size + 1)

            elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                brush_size = max(1, brush_size - 1)

        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_x, mouse_y = event.pos

                # Toolbar click
                if mouse_y < TOOLBAR_HEIGHT:
                    handle_toolbar_click(event.pos)

                # Start drawing on the canvas
                else:
                    drawing = True
                    start_pos = clamp_to_canvas(
                        get_canvas_position(event.pos)
                    )
                    last_pos = None

                    # Freehand drawing starts immediately
                    if current_tool in ("Brush", "Eraser"):
                        draw_on_canvas(event.pos)

        # Mouse movement
        if event.type == pygame.MOUSEMOTION and drawing:
            if current_tool in ("Brush", "Eraser"):
                draw_on_canvas(event.pos)

        # Mouse button released
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and drawing:
                end_pos = clamp_to_canvas(
                    get_canvas_position(event.pos)
                )

                # Finish geometric shape
                if current_tool not in ("Brush", "Eraser"):
                    draw_shape(
                        canvas,
                        current_tool,
                        start_pos,
                        end_pos,
                        current_color,
                        brush_size
                    )

                drawing = False
                start_pos = None
                last_pos = None

    # Draw the canvas
    screen.fill(WHITE)
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))

    # Draw shape preview while dragging
    if drawing and start_pos is not None:
        if current_tool not in ("Brush", "Eraser"):
            mouse_pos = pygame.mouse.get_pos()
            end_pos = clamp_to_canvas(
                get_canvas_position(mouse_pos)
            )

            preview = canvas.copy()

            draw_shape(
                preview,
                current_tool,
                start_pos,
                end_pos,
                current_color,
                brush_size
            )

            screen.blit(preview, (0, TOOLBAR_HEIGHT))

    # Draw toolbar on top
    draw_toolbar()

    pygame.display.flip()

pygame.quit()
sys.exit()
