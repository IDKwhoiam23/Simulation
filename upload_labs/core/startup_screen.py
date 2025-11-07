"""
Startup screen with save slot selection
"""

import pygame
from config.settings import SCREEN_WIDTH, SCREEN_HEIGHT, THEME
from core.save_system import get_save_info, SAVE_SLOTS
from utils.formatters import format_money, format_time


class StartupScreen:
    """Main menu with save slot selection"""

    def __init__(self):
        self.selected_slot = None
        self.mode = None  # "new" or "load"

    def render(self, surface):
        """Render startup screen"""
        # Background
        surface.fill(THEME["bg_dark"])

        # Title
        title_font = pygame.font.SysFont("Arial", 72, bold=True)
        title_text = title_font.render("UPLOAD LABS", True, THEME["accent_blue"])
        title_pos = (
            (SCREEN_WIDTH - title_text.get_width()) / 2,
            100
        )
        surface.blit(title_text, title_pos)

        # Subtitle
        subtitle_font = pygame.font.SysFont("Arial", 24)
        subtitle_text = subtitle_font.render("Build Your Data Empire", True, THEME["text_secondary"])
        subtitle_pos = (
            (SCREEN_WIDTH - subtitle_text.get_width()) / 2,
            180
        )
        surface.blit(subtitle_text, subtitle_pos)

        # Save slots
        slot_width = 400
        slot_height = 120
        slot_spacing = 20
        start_y = 280

        buttons = {}

        for slot in range(SAVE_SLOTS):
            slot_y = start_y + (slot_height + slot_spacing) * slot
            slot_x = (SCREEN_WIDTH - slot_width) / 2

            slot_rect = pygame.Rect(slot_x, slot_y, slot_width, slot_height)

            # Get save info
            save_info = get_save_info(slot)

            # Render slot
            if save_info:
                self.render_save_slot(surface, slot_rect, slot, save_info)
                buttons[f"load_{slot}"] = slot_rect
            else:
                self.render_empty_slot(surface, slot_rect, slot)
                buttons[f"new_{slot}"] = slot_rect

        # Version info
        version_font = pygame.font.SysFont("Arial", 14)
        version_text = version_font.render("v1.0.0 - Pygame Edition", True, THEME["text_disabled"])
        version_pos = (
            SCREEN_WIDTH - version_text.get_width() - 20,
            SCREEN_HEIGHT - 30
        )
        surface.blit(version_text, version_pos)

        return buttons

    def render_save_slot(self, surface, rect, slot, save_info):
        """Render a save slot with data"""
        # Background
        pygame.draw.rect(surface, THEME["bg_panel"], rect, border_radius=10)
        pygame.draw.rect(surface, THEME["accent_green"], rect, 3, border_radius=10)

        # Slot number
        font_title = pygame.font.SysFont("Arial", 20, bold=True)
        slot_text = font_title.render(f"Slot {slot + 1}", True, THEME["text_primary"])
        surface.blit(slot_text, (rect.x + 20, rect.y + 15))

        # Stats
        font = pygame.font.SysFont("Arial", 16)
        y = rect.y + 45

        stats = [
            f"Money: {format_money(save_info['money'])}",
            f"Buildings: {save_info['buildings']}",
            f"Prestige: {save_info['prestige_count']}x",
            f"Playtime: {format_time(save_info['playtime'])}",
        ]

        for stat in stats:
            stat_text = font.render(stat, True, THEME["text_secondary"])
            surface.blit(stat_text, (rect.x + 20, y))
            y += 20

        # "Click to Load" hint
        hint_font = pygame.font.SysFont("Arial", 14, italic=True)
        hint_text = hint_font.render("Click to load", True, THEME["accent_blue"])
        hint_pos = (
            rect.right - hint_text.get_width() - 20,
            rect.bottom - hint_text.get_height() - 10
        )
        surface.blit(hint_text, hint_pos)

    def render_empty_slot(self, surface, rect, slot):
        """Render an empty save slot"""
        # Background
        pygame.draw.rect(surface, THEME["button_normal"], rect, border_radius=10)
        pygame.draw.rect(surface, THEME["text_disabled"], rect, 3, border_radius=10)

        # Slot number
        font_title = pygame.font.SysFont("Arial", 20, bold=True)
        slot_text = font_title.render(f"Slot {slot + 1}", True, THEME["text_primary"])
        surface.blit(slot_text, (rect.x + 20, rect.y + 15))

        # "Empty" message
        font = pygame.font.SysFont("Arial", 18)
        empty_text = font.render("Empty Slot", True, THEME["text_disabled"])
        empty_pos = (
            rect.x + 20,
            rect.y + 50
        )
        surface.blit(empty_text, empty_pos)

        # "Click to Start New Game" hint
        hint_font = pygame.font.SysFont("Arial", 14, italic=True)
        hint_text = hint_font.render("Click to start new game", True, THEME["accent_green"])
        hint_pos = (
            rect.right - hint_text.get_width() - 20,
            rect.bottom - hint_text.get_height() - 10
        )
        surface.blit(hint_text, hint_pos)

    def handle_click(self, pos, buttons):
        """
        Handle click on startup screen

        Returns:
            (slot, mode) tuple or None
            mode is "new" or "load"
        """
        for button_id, rect in buttons.items():
            if rect.collidepoint(pos):
                # Parse button ID
                parts = button_id.split("_")
                mode = parts[0]  # "new" or "load"
                slot = int(parts[1])
                return (slot, mode)

        return None
