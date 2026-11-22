import pygame
import os
from datetime import datetime

from tools import flood_fill, draw_shape


pygame.init()

# Window settings
WIDTH = 1000
HEIGHT = 700
TOOLBAR_HEIGHT = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint Application - TSIS 2")

clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("Arial", 18)
small_font = pygame.font.SysFont("Arial", 14)
text_font = pygame.font.SysFont("Arial", 24)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (80, 80, 80)
BLUE = (80, 150, 255)
RED = (255, 0, 0)
GREEN = (0, 180, 0)
YELLOW = (255, 220, 0)
PURPLE = (160, 80, 200)
ORANGE = (255, 140, 0)

COLORS = [
    BLACK,
    WHITE,
    RED,
    GREEN,
    BLUE,
    YELLOW,
    PURPLE,
    ORANGE,
    (255, 150, 180),
    (100, 100, 100)
]

# Canvas
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

# Current settings
current_color = BLACK
brush_sizes = [2, 5, 10]
brush_size = 5

current_tool = "pencil"

# Drawing variables
drawing = False
start_pos = None
last_pos = None

# Text tool variables
typing_text = False
text_position = None
text_content = ""

# Available tools
TOOLS = [
    ("pencil", "Pencil"),
    ("line", "Line"),
    ("rectangle", "Rect"),
    ("circle", "Circle"),
    ("square", "Square"),
    ("right_triangle", "Right Tri"),
    ("equilateral_triangle", "Triangle"),
    ("rhombus", "Rhombus"),
    ("eraser", "Eraser"),
    ("fill", "Fill"),
    ("picker", "Picker"),
    ("text", "Text")
]

# Toolbar buttons
tool_buttons = []

button_x = 5
button_y = 5
button_width = 78
button_height = 30
button_gap = 3

for tool_name, label in TOOLS:
    if button_x + button_width > WIDTH - 5:
        button_x = 5
        button_y += 35

    rect = pygame.Rect(
        button_x,
        button_y,
        button_width,
        button_height
    )

    tool_buttons.append((rect, tool_name, label))
    button_x += button_width + button_gap

# Brush size buttons
size_buttons = []

size_x = 5
size_y = 70

for size in brush_sizes:
    rect = pygame.Rect(size_x, size_y, 55, 25)
    size_buttons.append((rect, size))
    size_x += 60

# Color buttons
color_buttons = []

color_x = 200
color_y = 70

for color in COLORS:
    rect = pygame.Rect(color_x, color_y, 25, 25)
    color_buttons.append((rect, color))
    color_x += 32


def draw_toolbar():
    pygame.draw.rect(
        screen,
        GRAY,
        (0, 0, WIDTH, TOOLBAR_HEIGHT)
    )

    # Tool buttons
    for rect, tool_name, label in tool_buttons:

        if current_tool == tool_name:
            button_color = BLUE
        else:
            button_color = WHITE

        pygame.draw.rect(
            screen,
            button_color,
            rect,
            border_radius=4
        )

        pygame.draw.rect(
            screen,
            DARK_GRAY,
            rect,
            1,
            border_radius=4
        )

        text_surface = small_font.render(
            label,
            True,
            BLACK
        )

        text_rect = text_surface.get_rect(
            center=rect.center
        )

        screen.blit(text_surface, text_rect)

    # Brush size buttons
    size_label = small_font.render(
        "Brush size:",
        True,
        BLACK
    )
    screen.blit(size_label, (5, 48))

    for rect, size in size_buttons:

        if brush_size == size:
            button_color = BLUE
        else:
            button_color = WHITE

        pygame.draw.rect(
            screen,
            button_color,
            rect,
            border_radius=4
        )

        pygame.draw.rect(
            screen,
            DARK_GRAY,
            rect,
            1
        )

        size_text = small_font.render(
            str(size),
            True,
            BLACK
        )

        screen.blit(
            size_text,
            size_text.get_rect(center=rect.center)
        )

    # Color buttons
    color_label = small_font.render(
        "Colors:",
        True,
        BLACK
    )
    screen.blit(color_label, (200, 48))

    for rect, color in color_buttons:

        pygame.draw.rect(
            screen,
            color,
            rect
        )

        border = BLACK if color != WHITE else DARK_GRAY

        pygame.draw.rect(
            screen,
            border,
            rect,
            1
        )

        if current_color == color:
            pygame.draw.rect(
                screen,
                BLUE,
                rect.inflate(4, 4),
                2
            )

    # Current tool and color information
    info = small_font.render(
        f"Tool: {current_tool} | Brush: {brush_size}px",
        True,
        BLACK
    )

    screen.blit(info, (570, 75))

    save_info = small_font.render(
        "Ctrl+S: Save | 1/2/3: Brush size",
        True,
        BLACK
    )

    screen.blit(save_info, (770, 75))


def save_canvas():
    if not os.path.exists("saves"):
        os.makedirs("saves")

    timestamp = datetime.now().strftime(
        "%Y-%m-%d_%H-%M-%S"
    )

    filename = f"saves/painting_{timestamp}.png"

    pygame.image.save(canvas, filename)

    print(f"Canvas saved: {filename}")


def get_canvas_position(mouse_pos):
    x, y = mouse_pos

    return (
        x,
        y - TOOLBAR_HEIGHT
    )


def is_inside_canvas(mouse_pos):
    x, y = mouse_pos

    return (
        0 <= x < WIDTH
        and TOOLBAR_HEIGHT <= y < HEIGHT
    )


def handle_toolbar_click(mouse_pos):
    global current_tool
    global brush_size
    global current_color

    # Select tool
    for rect, tool_name, label in tool_buttons:

        if rect.collidepoint(mouse_pos):
            current_tool = tool_name
            return True

    # Select brush size
    for rect, size in size_buttons:

        if rect.collidepoint(mouse_pos):
            brush_size = size
            return True

    # Select color
    for rect, color in color_buttons:

        if rect.collidepoint(mouse_pos):
            current_color = color
            return True

    return False


def draw_text_preview():
    if not typing_text or text_position is None:
        return

    preview = canvas.copy()

    if text_content:
        text_surface = text_font.render(
            text_content,
            True,
            current_color
        )

        preview.blit(
            text_surface,
            text_position
        )

    screen.blit(
        preview,
        (0, TOOLBAR_HEIGHT)
    )


running = True

while running:

    for event in pygame.event.get():

        # Close window
        if event.type == pygame.QUIT:
            running = False

        # Keyboard events
        elif event.type == pygame.KEYDOWN:

            # Text tool
            if typing_text:

                if event.key == pygame.K_RETURN:

                    if text_content:
                        text_surface = text_font.render(
                            text_content,
                            True,
                            current_color
                        )

                        canvas.blit(
                            text_surface,
                            text_position
                        )

                    typing_text = False
                    text_content = ""
                    text_position = None

                elif event.key == pygame.K_ESCAPE:

                    typing_text = False
                    text_content = ""
                    text_position = None

                elif event.key == pygame.K_BACKSPACE:

                    text_content = text_content[:-1]

                elif event.unicode and event.unicode.isprintable():

                    text_content += event.unicode

            else:

                # Save canvas: Ctrl + S
                if (
                    event.key == pygame.K_s
                    and pygame.key.get_mods() & pygame.KMOD_CTRL
                ):
                    save_canvas()

                # Brush size shortcuts
                elif event.key == pygame.K_1:
                    brush_size = 2

                elif event.key == pygame.K_2:
                    brush_size = 5

                elif event.key == pygame.K_3:
                    brush_size = 10

        # Mouse button pressed
        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse_pos = pygame.mouse.get_pos()

                # Toolbar
                if mouse_pos[1] < TOOLBAR_HEIGHT:

                    handle_toolbar_click(mouse_pos)

                # Canvas
                elif is_inside_canvas(mouse_pos):

                    pos = get_canvas_position(mouse_pos)

                    # Color picker
                    if current_tool == "picker":

                        current_color = canvas.get_at(pos)[:3]

                    # Flood fill
                    elif current_tool == "fill":

                        flood_fill(
                            canvas,
                            pos,
                            current_color
                        )

                    # Text tool
                    elif current_tool == "text":

                        typing_text = True
                        text_position = pos
                        text_content = ""

                    # Drawing tools
                    else:

                        drawing = True
                        start_pos = pos
                        last_pos = pos

                        # Pencil
                        if current_tool == "pencil":

                            pygame.draw.circle(
                                canvas,
                                current_color,
                                pos,
                                max(1, brush_size // 2)
                            )

                        # Eraser
                        elif current_tool == "eraser":

                            pygame.draw.circle(
                                canvas,
                                WHITE,
                                pos,
                                max(1, brush_size // 2)
                            )

        # Mouse movement
        elif event.type == pygame.MOUSEMOTION:

            if drawing and not typing_text:

                if is_inside_canvas(pygame.mouse.get_pos()):

                    current_pos = get_canvas_position(
                        pygame.mouse.get_pos()
                    )

                    # Pencil
                    if current_tool == "pencil":

                        pygame.draw.line(
                            canvas,
                            current_color,
                            last_pos,
                            current_pos,
                            brush_size
                        )

                        last_pos = current_pos

                    # Eraser
                    elif current_tool == "eraser":

                        pygame.draw.line(
                            canvas,
                            WHITE,
                            last_pos,
                            current_pos,
                            max(brush_size, 2)
                        )

                        last_pos = current_pos

        # Mouse button released
        elif event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1 and drawing:

                mouse_pos = pygame.mouse.get_pos()

                if is_inside_canvas(mouse_pos):

                    end_pos = get_canvas_position(mouse_pos)

                    if current_tool not in ("pencil", "eraser"):

                        draw_shape(
                            canvas,
                            current_tool,
                            current_color,
                            start_pos,
                            end_pos,
                            brush_size
                        )

                drawing = False
                start_pos = None
                last_pos = None

    # Draw everything
    screen.fill(WHITE)

    draw_toolbar()

    # Display canvas
    screen.blit(
        canvas,
        (0, TOOLBAR_HEIGHT)
    )

    # Live shape preview
    if drawing and start_pos is not None:

        if current_tool not in ("pencil", "eraser"):

            mouse_pos = pygame.mouse.get_pos()

            if is_inside_canvas(mouse_pos):

                end_pos = get_canvas_position(mouse_pos)

                preview = canvas.copy()

                draw_shape(
                    preview,
                    current_tool,
                    current_color,
                    start_pos,
                    end_pos,
                    brush_size
                )

                screen.blit(
                    preview,
                    (0, TOOLBAR_HEIGHT)
                )

    # Text preview
    if typing_text:
        draw_text_preview()

    pygame.display.flip()

    clock.tick(60)


pygame.quit()