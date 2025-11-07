#!/usr/bin/env python3
"""
Upload Labs - Main Game Loop
An incremental game about building a data processing empire
"""

import pygame
import sys
import time

# Core systems
from core.game_state import game_state
from core.camera import Camera
from core.save_system import save_game, load_game, create_new_game
from core.startup_screen import StartupScreen

# Entities
from entities.building import Building
from entities.connection import Connection

# Rendering
from rendering.grid_renderer import render_grid, render_grid_highlight, snap_to_grid
from rendering.building_renderer import (
    render_building, render_connection, render_placement_preview
)

# UI
from ui.ui_manager import UIManager

# Config
from config.settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GRID_SIZE, THEME
from config.buildings import BUILDINGS, can_place_building

# Utils
from utils.formatters import format_money


class Game:
    """Main game class"""

    def __init__(self):
        pygame.init()

        # Screen setup
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Upload Labs")
        self.clock = pygame.time.Clock()
        self.running = True

        # Game systems
        self.camera = Camera()
        self.ui_manager = UIManager()
        self.startup_screen = StartupScreen()

        # Game state
        self.current_screen = "startup"  # "startup", "game"
        self.last_save_time = time.time()
        self.auto_save_interval = 60.0  # Auto-save every 60 seconds

        # Interaction state
        self.dragging_connection_from = None  # Building we're dragging connection from
        self.dragging_connection_output_index = None
        self.mouse_world_pos = (0, 0)

    def run(self):
        """Main game loop"""
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0  # Delta time in seconds

            # Handle events
            self.handle_events()

            # Update
            if self.current_screen == "game":
                self.update(dt)

            # Render
            self.render()

        # Save and quit
        if self.current_screen == "game":
            save_game(game_state, game_state.save_slot)

        pygame.quit()
        sys.exit()

    def handle_events(self):
        """Handle pygame events"""
        mouse_pos = pygame.mouse.get_pos()

        # Update mouse world position
        if self.current_screen == "game":
            self.mouse_world_pos = self.camera.screen_to_world(mouse_pos[0], mouse_pos[1])

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self.handle_left_click(mouse_pos)
                elif event.button == 3:  # Right click
                    self.handle_right_click(mouse_pos)
                elif event.button == 4:  # Scroll up
                    self.camera.zoom_in(mouse_pos[0], mouse_pos[1])
                elif event.button == 5:  # Scroll down
                    self.camera.zoom_out(mouse_pos[0], mouse_pos[1])

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:  # Left click released
                    self.handle_left_release(mouse_pos)
                elif event.button == 3:  # Right click released
                    self.camera.end_pan()

            elif event.type == pygame.MOUSEMOTION:
                # Update camera pan if dragging
                if pygame.mouse.get_pressed()[2]:  # Right mouse button
                    if not self.camera.is_panning:
                        self.camera.start_pan(mouse_pos[0], mouse_pos[1])
                    else:
                        self.camera.update_pan(mouse_pos[0], mouse_pos[1])

    def handle_keydown(self, event):
        """Handle keyboard input"""
        if event.key == pygame.K_ESCAPE:
            # Cancel placement or close panels
            if game_state.selected_building_type:
                game_state.selected_building_type = None
            elif game_state.selected_building_instance:
                game_state.selected_building_instance = None
            else:
                self.current_screen = "startup"

        elif event.key == pygame.K_DELETE:
            # Delete selected building
            if game_state.selected_building_instance:
                self.delete_building(game_state.selected_building_instance)
                game_state.selected_building_instance = None

        elif event.key == pygame.K_SPACE:
            # Pause/resume selected building
            if game_state.selected_building_instance:
                game_state.selected_building_instance.toggle_pause()

        # Quick save
        elif event.key == pygame.K_F5:
            if self.current_screen == "game":
                save_game(game_state, game_state.save_slot)
                self.ui_manager.add_notification("Game Saved!", THEME["accent_green"])

        # Quick load
        elif event.key == pygame.K_F9:
            if self.current_screen == "game":
                load_game(game_state, game_state.save_slot)
                self.ui_manager.add_notification("Game Loaded!", THEME["accent_blue"])

    def handle_left_click(self, mouse_pos):
        """Handle left mouse click"""
        if self.current_screen == "startup":
            # Handle startup screen clicks
            buttons = self.startup_buttons
            result = self.startup_screen.handle_click(mouse_pos, buttons)
            if result:
                slot, mode = result
                if mode == "new":
                    create_new_game(game_state, slot)
                else:  # load
                    load_game(game_state, slot)

                self.current_screen = "game"
                self.camera.load_state(game_state)

        elif self.current_screen == "game":
            # Check UI clicks first
            if self.handle_ui_click(mouse_pos):
                return

            # Check if clicking on a building
            clicked_building = self.get_building_at_pos(self.mouse_world_pos)

            if clicked_building:
                # Check if it's a collector with money
                if clicked_building.requires_manual_collect and clicked_building.stored_money > 0:
                    collected = clicked_building.collect_money(game_state)
                    self.ui_manager.add_notification(f"+{format_money(collected)}", THEME["money"])
                else:
                    # Select building
                    game_state.selected_building_instance = clicked_building

            elif game_state.selected_building_type:
                # Place building
                grid_x, grid_y = snap_to_grid(self.mouse_world_pos[0], self.mouse_world_pos[1])
                self.place_building(game_state.selected_building_type, grid_x, grid_y)

    def handle_right_click(self, mouse_pos):
        """Handle right mouse click"""
        if self.current_screen == "game":
            # Start panning
            self.camera.start_pan(mouse_pos[0], mouse_pos[1])

    def handle_left_release(self, mouse_pos):
        """Handle left mouse button release"""
        if self.current_screen == "game":
            # If we were dragging a connection, complete it
            if self.dragging_connection_from:
                # Check if we released over a building
                target_building = self.get_building_at_pos(self.mouse_world_pos)
                if target_building and target_building != self.dragging_connection_from:
                    # Create connection
                    self.create_connection(
                        self.dragging_connection_from,
                        target_building,
                        self.dragging_connection_output_index,
                        0  # Default to first input
                    )

                # Clear dragging state
                self.dragging_connection_from = None
                self.dragging_connection_output_index = None

    def handle_ui_click(self, mouse_pos):
        """Handle UI element clicks. Returns True if UI was clicked."""
        # Check hotbar
        if hasattr(self, 'hotbar_buttons'):
            for building_id, rect in self.hotbar_buttons.items():
                if rect.collidepoint(mouse_pos):
                    # Check if can afford
                    definition = BUILDINGS[building_id]
                    if game_state.can_afford(definition["cost"]):
                        game_state.selected_building_type = building_id
                        game_state.selected_building_instance = None
                    else:
                        self.ui_manager.add_notification(
                            "Not enough money!",
                            THEME["accent_red"]
                        )
                    return True

        # Check top bar buttons
        if hasattr(self, 'top_bar_buttons'):
            if self.top_bar_buttons["menu_button"].collidepoint(mouse_pos):
                self.current_screen = "startup"
                return True

        # Check building info panel buttons
        if game_state.selected_building_instance and hasattr(self, 'info_panel_buttons'):
            if self.info_panel_buttons["close_button"].collidepoint(mouse_pos):
                game_state.selected_building_instance = None
                return True
            elif self.info_panel_buttons["pause_button"].collidepoint(mouse_pos):
                game_state.selected_building_instance.toggle_pause()
                return True
            elif self.info_panel_buttons["delete_button"].collidepoint(mouse_pos):
                self.delete_building(game_state.selected_building_instance)
                game_state.selected_building_instance = None
                return True

        return False

    def get_building_at_pos(self, world_pos):
        """Get building at world position"""
        world_x, world_y = world_pos

        for building in game_state.placed_buildings:
            rect = building.get_screen_rect(GRID_SIZE)
            if (rect["x"] <= world_x <= rect["x"] + rect["width"] and
                rect["y"] <= world_y <= rect["y"] + rect["height"]):
                return building

        return None

    def place_building(self, building_id, grid_x, grid_y):
        """Place a building"""
        # Check if can afford
        definition = BUILDINGS[building_id]
        cost = definition["cost"]

        if not game_state.can_afford(cost):
            self.ui_manager.add_notification("Not enough money!", THEME["accent_red"])
            return

        # Check if placement is valid
        if not self.is_valid_placement(building_id, grid_x, grid_y):
            self.ui_manager.add_notification("Invalid placement!", THEME["accent_red"])
            return

        # Check max placeable limit
        if not can_place_building(game_state, building_id):
            self.ui_manager.add_notification("Max limit reached!", THEME["accent_red"])
            return

        # Create and place building
        building = Building(building_id, grid_x, grid_y)
        game_state.placed_buildings.append(building)

        # Spend money
        game_state.spend_money(cost)

        # Update statistics
        game_state.total_buildings_built += 1

        # Notification
        self.ui_manager.add_notification(
            f"{definition['name']} built!",
            THEME.get(definition["category"], THEME["accent_green"])
        )

        # Clear selection after placing
        game_state.selected_building_type = None

    def is_valid_placement(self, building_id, grid_x, grid_y):
        """Check if building placement is valid (no overlap)"""
        definition = BUILDINGS[building_id]
        width, height = definition["size"]

        # Check overlap with existing buildings
        for building in game_state.placed_buildings:
            b_width, b_height = building.size

            # Check if rectangles overlap
            if not (grid_x + width <= building.grid_x or
                    grid_x >= building.grid_x + b_width or
                    grid_y + height <= building.grid_y or
                    grid_y >= building.grid_y + b_height):
                return False

        return True

    def create_connection(self, from_building, to_building, from_output_index, to_input_index):
        """Create a connection between two buildings"""
        # Create connection
        connection = Connection(from_building, to_building, from_output_index, to_input_index)

        # Validate
        if not connection.is_valid():
            self.ui_manager.add_notification("Invalid connection!", THEME["accent_red"])
            return

        # Check if connection already exists
        for existing in game_state.connections:
            if (existing.from_building == from_building and
                existing.to_building == to_building and
                existing.from_output_index == from_output_index and
                existing.to_input_index == to_input_index):
                self.ui_manager.add_notification("Connection already exists!", THEME["accent_red"])
                return

        # Add connection
        game_state.connections.append(connection)
        game_state.total_connections_made += 1

        self.ui_manager.add_notification("Connection created!", THEME["accent_green"])

    def delete_building(self, building):
        """Delete a building and its connections"""
        # Remove all connections to/from this building
        game_state.connections = [
            c for c in game_state.connections
            if c.from_building != building and c.to_building != building
        ]

        # Remove building
        game_state.placed_buildings.remove(building)

        self.ui_manager.add_notification("Building deleted", THEME["accent_red"])

    def update(self, dt):
        """Update game state"""
        # Update playtime
        game_state.playtime += dt

        # Update camera
        keys = pygame.key.get_pressed()
        mouse_pos = pygame.mouse.get_pos()
        self.camera.update(dt, keys, mouse_pos)

        # Update buildings
        for building in game_state.placed_buildings:
            building.update(dt, game_state)

        # Update connections
        for connection in game_state.connections:
            connection.update(dt, game_state)

        # Auto-save
        if time.time() - self.last_save_time > self.auto_save_interval:
            save_game(game_state, game_state.save_slot)
            self.last_save_time = time.time()
            self.ui_manager.add_notification("Auto-saved", THEME["text_secondary"], lifetime=1.0)

    def render(self):
        """Render everything"""
        self.screen.fill(THEME["bg_dark"])

        if self.current_screen == "startup":
            self.startup_buttons = self.startup_screen.render(self.screen)

        elif self.current_screen == "game":
            # Render world
            render_grid(self.screen, self.camera)

            # Render connections
            for connection in game_state.connections:
                render_connection(self.screen, self.camera, connection)

            # Render buildings
            for building in game_state.placed_buildings:
                is_selected = building == game_state.selected_building_instance
                render_building(self.screen, self.camera, building, is_selected)

            # Render placement preview
            if game_state.selected_building_type:
                grid_x, grid_y = snap_to_grid(self.mouse_world_pos[0], self.mouse_world_pos[1])
                can_place = self.is_valid_placement(game_state.selected_building_type, grid_x, grid_y)
                render_placement_preview(
                    self.screen,
                    self.camera,
                    game_state.selected_building_type,
                    grid_x,
                    grid_y,
                    can_place
                )

            # Render UI
            self.top_bar_buttons = self.ui_manager.render_top_bar(self.screen, game_state)
            self.hotbar_buttons = self.ui_manager.render_hotbar(self.screen, game_state, self.camera)

            # Render building info panel
            if game_state.selected_building_instance:
                self.info_panel_buttons = self.ui_manager.render_info_panel(self.screen, game_state)

            # Render notifications
            self.ui_manager.render_notifications(self.screen, self.clock.get_time() / 1000.0)

            # Render tooltip
            mouse_pos = pygame.mouse.get_pos()
            self.ui_manager.render_tooltip(self.screen, mouse_pos)

        pygame.display.flip()


def main():
    """Entry point"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
