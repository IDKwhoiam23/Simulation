"""
Building rendering system
"""

import pygame
from config.settings import GRID_SIZE, THEME
from utils.formatters import format_money, format_number


def render_building(surface, camera, building, is_selected=False):
    """Render a building"""
    rect = building.get_screen_rect(GRID_SIZE)

    # Convert world to screen coordinates
    screen_x, screen_y = camera.world_to_screen(rect["x"], rect["y"])
    screen_width = rect["width"] * camera.zoom
    screen_height = rect["height"] * camera.zoom

    # Don't render if too small or off-screen
    if screen_width < 2 or screen_height < 2:
        return

    # Get building color
    color = THEME.get(building.category, (100, 100, 100))

    # Darken if paused
    if building.is_paused:
        color = tuple(c // 2 for c in color)

    # Draw building background
    building_rect = pygame.Rect(screen_x, screen_y, screen_width, screen_height)
    pygame.draw.rect(surface, color, building_rect, border_radius=int(5 * camera.zoom))

    # Draw border
    border_color = (255, 255, 255) if is_selected else tuple(min(255, c + 40) for c in color)
    border_width = max(2, int(3 * camera.zoom))
    pygame.draw.rect(surface, border_color, building_rect, border_width, border_radius=int(5 * camera.zoom))

    # Draw processing progress bar
    if building.processing_time > 0 and building.processing_progress > 0:
        progress = building.processing_progress / building.processing_time
        progress_width = screen_width * progress
        progress_height = max(3, int(6 * camera.zoom))
        progress_rect = pygame.Rect(
            screen_x,
            screen_y + screen_height - progress_height,
            progress_width,
            progress_height
        )
        pygame.draw.rect(surface, (100, 255, 100), progress_rect)

    # Draw building name and info (only if zoomed in enough)
    if camera.zoom >= 0.8:
        font_size = max(12, int(16 * camera.zoom))
        font = pygame.font.SysFont("Arial", font_size)

        # Building name
        name_text = font.render(building.name, True, (255, 255, 255))
        name_pos = (
            screen_x + (screen_width - name_text.get_width()) / 2,
            screen_y + 5 * camera.zoom
        )
        surface.blit(name_text, name_pos)

        # For collectors, show stored money
        if building.requires_manual_collect and building.stored_money > 0:
            money_text = font.render(format_money(building.stored_money), True, (100, 255, 100))
            money_pos = (
                screen_x + (screen_width - money_text.get_width()) / 2,
                screen_y + screen_height / 2
            )
            surface.blit(money_text, money_pos)

            # Draw pulsing "COLLECT" indicator
            collect_font = pygame.font.SysFont("Arial", font_size, bold=True)
            collect_text = collect_font.render("COLLECT!", True, (255, 255, 100))
            collect_pos = (
                screen_x + (screen_width - collect_text.get_width()) / 2,
                screen_y + screen_height / 2 + 20 * camera.zoom
            )
            surface.blit(collect_text, collect_pos)

    # Draw input/output ports (only if zoomed in)
    if camera.zoom >= 1.0:
        render_ports(surface, camera, building)


def render_ports(surface, camera, building):
    """Render input and output ports"""
    port_radius = max(3, int(5 * camera.zoom))

    # Render output ports (right side)
    for i, output in enumerate(building.outputs):
        world_x, world_y = building.get_output_port_pos(i, GRID_SIZE)
        screen_x, screen_y = camera.world_to_screen(world_x, world_y)

        # Get resource color
        resource_type = output.get("type", "unknown")
        port_color = get_resource_color(resource_type)

        pygame.draw.circle(surface, port_color, (int(screen_x), int(screen_y)), port_radius)
        pygame.draw.circle(surface, (255, 255, 255), (int(screen_x), int(screen_y)), port_radius, 1)

    # Render input ports (left side)
    for i, input_comp in enumerate(building.inputs):
        world_x, world_y = building.get_input_port_pos(i, GRID_SIZE)
        screen_x, screen_y = camera.world_to_screen(world_x, world_y)

        # Get resource color
        resource_type = input_comp.get("type", "unknown")
        port_color = get_resource_color(resource_type)

        pygame.draw.circle(surface, port_color, (int(screen_x), int(screen_y)), port_radius)
        pygame.draw.circle(surface, (255, 255, 255), (int(screen_x), int(screen_y)), port_radius, 1)


def get_resource_color(resource_type):
    """Get color for a resource type"""
    # Check for file types
    if resource_type.startswith("file_"):
        file_type = resource_type.replace("file_", "")
        return THEME.get(f"file_{file_type}", (200, 200, 200))

    # Check for bandwidth
    if "bandwidth" in resource_type:
        if "down" in resource_type:
            return THEME["bandwidth_down"]
        else:
            return THEME["bandwidth_up"]

    # Other resources
    return THEME.get(resource_type, (150, 150, 150))


def render_connection(surface, camera, connection):
    """Render a connection between buildings"""
    from config.settings import CONNECTION_WIDTH, CONNECTION_COLORS

    # Get start and end positions
    start_x, start_y = connection.get_start_pos(GRID_SIZE)
    end_x, end_y = connection.get_end_pos(GRID_SIZE)

    # Convert to screen coordinates
    screen_start_x, screen_start_y = camera.world_to_screen(start_x, start_y)
    screen_end_x, screen_end_y = camera.world_to_screen(end_x, end_y)

    # Get connection color based on resource type
    resource_type = connection.resource_type
    color = get_resource_color(resource_type)

    # Draw connection line
    line_width = max(2, int(CONNECTION_WIDTH * camera.zoom))
    pygame.draw.line(
        surface,
        color,
        (screen_start_x, screen_start_y),
        (screen_end_x, screen_end_y),
        line_width
    )

    # Draw flow animation (moving dots)
    if camera.zoom >= 0.7:
        render_flow_animation(
            surface,
            (screen_start_x, screen_start_y),
            (screen_end_x, screen_end_y),
            connection.flow_animation_offset,
            color
        )


def render_flow_animation(surface, start_pos, end_pos, offset, color):
    """Render animated flow dots along connection"""
    import math

    start_x, start_y = start_pos
    end_x, end_y = end_pos

    # Calculate distance
    dx = end_x - start_x
    dy = end_y - start_y
    distance = math.sqrt(dx * dx + dy * dy)

    if distance < 1:
        return

    # Normalize direction
    dx /= distance
    dy /= distance

    # Draw dots every 50 pixels, offset by animation
    num_dots = max(1, int(distance / 50))
    for i in range(num_dots):
        t = ((i * 50 + offset) % distance) / distance
        dot_x = start_x + dx * distance * t
        dot_y = start_y + dy * distance * t

        # Draw dot
        pygame.draw.circle(surface, (255, 255, 255), (int(dot_x), int(dot_y)), 3)


def render_placement_preview(surface, camera, building_id, grid_x, grid_y, can_place):
    """Render preview of building being placed"""
    from config.buildings import BUILDINGS

    if building_id not in BUILDINGS:
        return

    definition = BUILDINGS[building_id]
    width, height = definition["size"]

    # Choose color based on whether placement is valid
    color = (100, 255, 100) if can_place else (255, 100, 100)

    # Render grid highlight
    from rendering.grid_renderer import render_grid_highlight
    render_grid_highlight(surface, camera, grid_x, grid_y, width, height, color, alpha=80)

    # Render building name
    font = pygame.font.SysFont("Arial", 18, bold=True)
    name_text = font.render(definition["name"], True, (255, 255, 255))

    world_x = grid_x * GRID_SIZE + (width * GRID_SIZE) / 2
    world_y = grid_y * GRID_SIZE - 30
    screen_x, screen_y = camera.world_to_screen(world_x, world_y)

    text_pos = (screen_x - name_text.get_width() / 2, screen_y)
    surface.blit(name_text, text_pos)
