"""
Grid rendering system
"""

import pygame
from config.settings import GRID_SIZE, GRID_COLOR, GRID_LINE_WIDTH, THEME


def render_grid(surface, camera):
    """Render the background grid"""
    from config.settings import SCREEN_WIDTH, SCREEN_HEIGHT

    # Get visible grid bounds
    grid_left, grid_top, grid_right, grid_bottom = camera.get_visible_grid_bounds(GRID_SIZE)

    # Draw vertical lines
    for grid_x in range(grid_left, grid_right + 1):
        world_x = grid_x * GRID_SIZE
        screen_x, screen_y_top = camera.world_to_screen(world_x, grid_top * GRID_SIZE)
        _, screen_y_bottom = camera.world_to_screen(world_x, grid_bottom * GRID_SIZE)

        if 0 <= screen_x <= SCREEN_WIDTH:
            pygame.draw.line(
                surface,
                GRID_COLOR,
                (screen_x, max(0, screen_y_top)),
                (screen_x, min(SCREEN_HEIGHT, screen_y_bottom)),
                GRID_LINE_WIDTH
            )

    # Draw horizontal lines
    for grid_y in range(grid_top, grid_bottom + 1):
        world_y = grid_y * GRID_SIZE
        screen_x_left, screen_y = camera.world_to_screen(grid_left * GRID_SIZE, world_y)
        screen_x_right, _ = camera.world_to_screen(grid_right * GRID_SIZE, world_y)

        if 0 <= screen_y <= SCREEN_HEIGHT:
            pygame.draw.line(
                surface,
                GRID_COLOR,
                (max(0, screen_x_left), screen_y),
                (min(SCREEN_WIDTH, screen_x_right), screen_y),
                GRID_LINE_WIDTH
            )


def render_grid_highlight(surface, camera, grid_x, grid_y, width, height, color, alpha=100):
    """Render a highlighted grid area (for building placement preview)"""
    # Convert grid to world coordinates
    world_x = grid_x * GRID_SIZE
    world_y = grid_y * GRID_SIZE
    world_width = width * GRID_SIZE
    world_height = height * GRID_SIZE

    # Convert to screen coordinates
    screen_x, screen_y = camera.world_to_screen(world_x, world_y)
    screen_width = world_width * camera.zoom
    screen_height = world_height * camera.zoom

    # Create semi-transparent surface
    highlight_surface = pygame.Surface((screen_width, screen_height))
    highlight_surface.set_alpha(alpha)
    highlight_surface.fill(color)

    surface.blit(highlight_surface, (screen_x, screen_y))

    # Draw border
    pygame.draw.rect(
        surface,
        color,
        (screen_x, screen_y, screen_width, screen_height),
        max(2, int(3 * camera.zoom))
    )


def snap_to_grid(world_x, world_y, grid_size=GRID_SIZE):
    """Snap world coordinates to grid"""
    grid_x = int(world_x / grid_size)
    grid_y = int(world_y / grid_size)
    return (grid_x, grid_y)
