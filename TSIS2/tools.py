import pygame
import math


def flood_fill(surface, start_pos, new_color):
    width, height = surface.get_size()
    x, y = start_pos

    if not (0 <= x < width and 0 <= y < height):
        return

    target_color = surface.get_at((x, y))

    if target_color == new_color:
        return

    pixels = surface.get_locked()
    if pixels:
        surface.unlock()

    stack = [(x, y)]

    while stack:
        x, y = stack.pop()

        if not (0 <= x < width and 0 <= y < height):
            continue

        if surface.get_at((x, y)) != target_color:
            continue

        surface.set_at((x, y), new_color)

        stack.append((x + 1, y))
        stack.append((x - 1, y))
        stack.append((x, y + 1))
        stack.append((x, y - 1))


def draw_shape(surface, tool, color, start, end, brush_size):
    x1, y1 = start
    x2, y2 = end

    left = min(x1, x2)
    top = min(y1, y2)
    width = abs(x2 - x1)
    height = abs(y2 - y1)

    if width == 0 and height == 0:
        return

    if tool == "line":
        pygame.draw.line(surface, color, start, end, brush_size)

    elif tool == "rectangle":
        rect = pygame.Rect(left, top, width, height)
        pygame.draw.rect(surface, color, rect, brush_size)

    elif tool == "circle":
        radius = int(math.sqrt(width ** 2 + height ** 2) / 2)
        center = ((x1 + x2) // 2, (y1 + y2) // 2)
        pygame.draw.circle(surface, color, center, radius, brush_size)

    elif tool == "square":
        side = max(width, height)
        rect = pygame.Rect(left, top, side, side)
        pygame.draw.rect(surface, color, rect, brush_size)

    elif tool == "right_triangle":
        points = [
            (x1, y1),
            (x2, y2),
            (x1, y2)
        ]
        pygame.draw.polygon(surface, color, points, brush_size)

    elif tool == "equilateral_triangle":
        side = max(width, height)
        triangle_height = int(side * math.sqrt(3) / 2)

        points = [
            (x1, y2),
            (x1 + side, y2),
            (x1 + side // 2, y2 - triangle_height)
        ]
        pygame.draw.polygon(surface, color, points, brush_size)

    elif tool == "rhombus":
        points = [
            ((x1 + x2) // 2, y1),
            (x2, (y1 + y2) // 2),
            ((x1 + x2) // 2, y2),
            (x1, (y1 + y2) // 2)
        ]
        pygame.draw.polygon(surface, color, points, brush_size)