"""
Camera system for pan and zoom
"""

import pygame
from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    CAMERA_SPEED, ZOOM_SPEED,
    MIN_ZOOM, MAX_ZOOM
)


class Camera:
    """Camera for panning and zooming the game world"""

    def __init__(self):
        self.x = 0
        self.y = 0
        self.zoom = 1.0

        # Pan state
        self.is_panning = False
        self.pan_start_x = 0
        self.pan_start_y = 0
        self.pan_start_camera_x = 0
        self.pan_start_camera_y = 0

    def update(self, dt, keys, mouse_pos):
        """Update camera (keyboard pan, etc.)"""
        # Keyboard panning
        pan_speed = CAMERA_SPEED * dt / self.zoom

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= pan_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += pan_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= pan_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += pan_speed

    def start_pan(self, mouse_x, mouse_y):
        """Start panning with mouse"""
        self.is_panning = True
        self.pan_start_x = mouse_x
        self.pan_start_y = mouse_y
        self.pan_start_camera_x = self.x
        self.pan_start_camera_y = self.y

    def update_pan(self, mouse_x, mouse_y):
        """Update pan position"""
        if not self.is_panning:
            return

        dx = mouse_x - self.pan_start_x
        dy = mouse_y - self.pan_start_y

        self.x = self.pan_start_camera_x - dx / self.zoom
        self.y = self.pan_start_camera_y - dy / self.zoom

    def end_pan(self):
        """Stop panning"""
        self.is_panning = False

    def zoom_in(self, mouse_x=None, mouse_y=None):
        """Zoom in (optionally toward mouse position)"""
        old_zoom = self.zoom
        self.zoom = min(MAX_ZOOM, self.zoom + ZOOM_SPEED)

        # Zoom toward mouse position
        if mouse_x is not None and mouse_y is not None:
            self._adjust_for_zoom(old_zoom, self.zoom, mouse_x, mouse_y)

    def zoom_out(self, mouse_x=None, mouse_y=None):
        """Zoom out (optionally from mouse position)"""
        old_zoom = self.zoom
        self.zoom = max(MIN_ZOOM, self.zoom - ZOOM_SPEED)

        # Zoom from mouse position
        if mouse_x is not None and mouse_y is not None:
            self._adjust_for_zoom(old_zoom, self.zoom, mouse_x, mouse_y)

    def _adjust_for_zoom(self, old_zoom, new_zoom, mouse_x, mouse_y):
        """Adjust camera position to zoom toward/from mouse"""
        # Get world position of mouse before zoom
        world_x_before = (mouse_x / old_zoom) + self.x
        world_y_before = (mouse_y / old_zoom) + self.y

        # Get world position of mouse after zoom
        world_x_after = (mouse_x / new_zoom) + self.x
        world_y_after = (mouse_y / new_zoom) + self.y

        # Adjust camera to keep world position under mouse the same
        self.x += (world_x_before - world_x_after)
        self.y += (world_y_before - world_y_after)

    def screen_to_world(self, screen_x, screen_y):
        """Convert screen coordinates to world coordinates"""
        world_x = (screen_x / self.zoom) + self.x
        world_y = (screen_y / self.zoom) + self.y
        return (world_x, world_y)

    def world_to_screen(self, world_x, world_y):
        """Convert world coordinates to screen coordinates"""
        screen_x = (world_x - self.x) * self.zoom
        screen_y = (world_y - self.y) * self.zoom
        return (screen_x, screen_y)

    def is_visible(self, world_x, world_y, width, height):
        """Check if a rectangle is visible on screen"""
        screen_x, screen_y = self.world_to_screen(world_x, world_y)

        # Check if rectangle intersects screen
        if screen_x + width * self.zoom < 0:
            return False
        if screen_y + height * self.zoom < 0:
            return False
        if screen_x > SCREEN_WIDTH:
            return False
        if screen_y > SCREEN_HEIGHT:
            return False

        return True

    def get_visible_grid_bounds(self, grid_size):
        """Get the range of grid cells visible on screen"""
        # Top-left world position
        world_left = self.x
        world_top = self.y

        # Bottom-right world position
        world_right = self.x + (SCREEN_WIDTH / self.zoom)
        world_bottom = self.y + (SCREEN_HEIGHT / self.zoom)

        # Convert to grid coordinates
        grid_left = int(world_left / grid_size) - 1
        grid_top = int(world_top / grid_size) - 1
        grid_right = int(world_right / grid_size) + 2
        grid_bottom = int(world_bottom / grid_size) + 2

        return (grid_left, grid_top, grid_right, grid_bottom)

    def save_state(self, game_state):
        """Save camera state to game state"""
        game_state.camera_x = self.x
        game_state.camera_y = self.y
        game_state.camera_zoom = self.zoom

    def load_state(self, game_state):
        """Load camera state from game state"""
        self.x = game_state.camera_x
        self.y = game_state.camera_y
        self.zoom = game_state.camera_zoom
