import pygame
import math

def draw_line(surface, color, start, end, size):
    pygame.draw.line(surface, color, start, end, size)


def draw_rect(surface, color, x1, y1, x2, y2):
    rect = pygame.Rect(min(x1, x2), min(y1, y2),
                       abs(x2 - x1), abs(y2 - y1))
    pygame.draw.rect(surface, color, rect, 2)


def draw_circle(surface, color, x1, y1, x2, y2):
    cx = (x1 + x2) // 2
    cy = (y1 + y2) // 2
    radius = int(math.hypot(x2 - x1, y2 - y1) / 2)
    if radius > 0:
        pygame.draw.circle(surface, color, (cx, cy), radius, 2)


def flood_fill(surface, x, y, color, w, h):
    target = surface.get_at((x, y))
    if target == color:
        return

    stack = [(x, y)]

    while stack:
        x, y = stack.pop()

        if 0 <= x < w and 0 <= y < h:
            if surface.get_at((x, y)) == target:
                surface.set_at((x, y), color)

                stack.append((x+1,y))
                stack.append((x-1,y))
                stack.append((x,y+1))
                stack.append((x,y-1))