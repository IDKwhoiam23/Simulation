"""
UI Manager - coordinates all UI panels and overlays
"""

import pygame
from config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    TOP_BAR_HEIGHT, HOTBAR_HEIGHT,
    THEME
)
from utils.formatters import format_money, format_number


class UIManager:
    """Manages all UI elements"""

    def __init__(self):
        self.active_panel = None
        self.notification_queue = []
        self.tooltip_text = None
        self.tooltip_pos = (0, 0)

    def render_top_bar(self, surface, game_state):
        """Render top status bar with currencies"""
        # Background
        bar_rect = pygame.Rect(0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT)
        pygame.draw.rect(surface, THEME["bg_panel"], bar_rect)
        pygame.draw.line(surface, THEME["accent_blue"], (0, TOP_BAR_HEIGHT), (SCREEN_WIDTH, TOP_BAR_HEIGHT), 2)

        # Font
        font = pygame.font.SysFont("Arial", 24, bold=True)
        small_font = pygame.font.SysFont("Arial", 18)

        x = 20
        y = (TOP_BAR_HEIGHT - font.get_height()) / 2

        # Money
        money_text = font.render(f"💰 {format_money(game_state.money)}", True, THEME["money"])
        surface.blit(money_text, (x, y))
        x += money_text.get_width() + 40

        # Gems
        gems_text = font.render(f"💎 {game_state.gems}", True, THEME["gems"])
        surface.blit(gems_text, (x, y))
        x += gems_text.get_width() + 40

        # Research Points
        if game_state.research_points > 0 or game_state.is_tech_unlocked("research_fundamentals"):
            rp_text = font.render(f"🔬 {format_number(game_state.research_points)}", True, THEME["research"])
            surface.blit(rp_text, (x, y))
            x += rp_text.get_width() + 40

        # Prestige Points
        if game_state.prestige_points > 0:
            pp_text = font.render(f"⭐ {game_state.prestige_points} PP", True, THEME["prestige"])
            surface.blit(pp_text, (x, y))
            x += pp_text.get_width() + 40

        # Right side - buttons
        button_y = 10
        button_height = TOP_BAR_HEIGHT - 20
        button_width = 100

        # Tech Tree button
        tech_x = SCREEN_WIDTH - button_width - 20
        tech_button = pygame.Rect(tech_x, button_y, button_width, button_height)
        self.render_button(surface, tech_button, "Tech Tree", THEME["accent_purple"])

        # Upgrades button
        upgrades_x = tech_x - button_width - 10
        upgrades_button = pygame.Rect(upgrades_x, button_y, button_width, button_height)
        self.render_button(surface, upgrades_button, "Upgrades", THEME["accent_green"])

        # Menu button
        menu_x = upgrades_x - button_width - 10
        menu_button = pygame.Rect(menu_x, button_y, button_width, button_height)
        self.render_button(surface, menu_button, "Menu", THEME["accent_blue"])

        return {
            "tech_button": tech_button,
            "upgrades_button": upgrades_button,
            "menu_button": menu_button,
        }

    def render_hotbar(self, surface, game_state, camera):
        """Render bottom hotbar with buildable buildings"""
        from config.buildings import BUILDINGS, get_unlocked_buildings

        # Background
        bar_rect = pygame.Rect(0, SCREEN_HEIGHT - HOTBAR_HEIGHT, SCREEN_WIDTH, HOTBAR_HEIGHT)
        pygame.draw.rect(surface, THEME["bg_panel"], bar_rect)
        pygame.draw.line(surface, THEME["accent_blue"], (0, SCREEN_HEIGHT - HOTBAR_HEIGHT), (SCREEN_WIDTH, SCREEN_HEIGHT - HOTBAR_HEIGHT), 2)

        # Get unlocked buildings
        unlocked = get_unlocked_buildings(game_state)

        # Render building slots
        slot_size = 80
        slot_spacing = 10
        x = 20
        y = SCREEN_HEIGHT - HOTBAR_HEIGHT + 10

        hotbar_buttons = {}

        for i, building_id in enumerate(unlocked[:10]):  # Max 10 in hotbar
            definition = BUILDINGS[building_id]

            # Slot rect
            slot_rect = pygame.Rect(x, y, slot_size, slot_size)

            # Selected highlight
            is_selected = game_state.selected_building_type == building_id
            slot_color = THEME["button_active"] if is_selected else THEME["button_normal"]

            pygame.draw.rect(surface, slot_color, slot_rect, border_radius=8)
            pygame.draw.rect(surface, THEME["accent_blue"], slot_rect, 2, border_radius=8)

            # Building icon (colored square for now)
            icon_size = 50
            icon_x = x + (slot_size - icon_size) / 2
            icon_y = y + 5
            icon_rect = pygame.Rect(icon_x, icon_y, icon_size, icon_size)
            icon_color = THEME.get(definition["category"], (100, 100, 100))
            pygame.draw.rect(surface, icon_color, icon_rect, border_radius=5)

            # Cost below
            font = pygame.font.SysFont("Arial", 12)
            cost_text = font.render(format_money(definition["cost"]), True, THEME["text_primary"])
            cost_pos = (x + (slot_size - cost_text.get_width()) / 2, y + slot_size - 15)
            surface.blit(cost_text, cost_pos)

            # Store button for click detection
            hotbar_buttons[building_id] = slot_rect

            x += slot_size + slot_spacing

        return hotbar_buttons

    def render_button(self, surface, rect, text, color, is_hovered=False):
        """Render a button"""
        # Background
        bg_color = tuple(min(255, c + 20) for c in color) if is_hovered else color
        pygame.draw.rect(surface, bg_color, rect, border_radius=8)

        # Border
        border_color = tuple(min(255, c + 40) for c in color)
        pygame.draw.rect(surface, border_color, rect, 2, border_radius=8)

        # Text
        font = pygame.font.SysFont("Arial", 16, bold=True)
        text_surface = font.render(text, True, (255, 255, 255))
        text_pos = (
            rect.x + (rect.width - text_surface.get_width()) / 2,
            rect.y + (rect.height - text_surface.get_height()) / 2
        )
        surface.blit(text_surface, text_pos)

    def render_info_panel(self, surface, game_state):
        """Render info panel showing current selection or stats"""
        if game_state.selected_building_instance:
            self.render_building_info(surface, game_state.selected_building_instance, game_state)

    def render_building_info(self, surface, building, game_state):
        """Render building info panel"""
        panel_width = 300
        panel_height = 400
        panel_x = SCREEN_WIDTH - panel_width - 20
        panel_y = TOP_BAR_HEIGHT + 20

        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)

        # Background
        pygame.draw.rect(surface, THEME["bg_panel"], panel_rect, border_radius=15)
        pygame.draw.rect(surface, THEME["accent_blue"], panel_rect, 3, border_radius=15)

        # Title
        font_title = pygame.font.SysFont("Arial", 20, bold=True)
        title_text = font_title.render(building.name, True, THEME["text_primary"])
        title_pos = (panel_x + 15, panel_y + 15)
        surface.blit(title_text, title_pos)

        # Close button
        close_button = pygame.Rect(panel_x + panel_width - 35, panel_y + 10, 25, 25)
        pygame.draw.circle(surface, (200, 80, 80), close_button.center, 12)
        font_x = pygame.font.SysFont("Arial", 16, bold=True)
        x_text = font_x.render("X", True, (255, 255, 255))
        x_pos = (close_button.centerx - x_text.get_width() / 2, close_button.centery - x_text.get_height() / 2)
        surface.blit(x_text, x_pos)

        # Building info
        font = pygame.font.SysFont("Arial", 14)
        y = panel_y + 50

        # Description
        desc_text = font.render(building.definition["description"][:40], True, THEME["text_secondary"])
        surface.blit(desc_text, (panel_x + 15, y))
        y += 30

        # Stats
        stats = [
            f"Status: {'Paused' if building.is_paused else 'Active'}",
            f"Processed: {building.total_processed}",
            f"Uptime: {building.uptime:.1f}s",
        ]

        for stat in stats:
            stat_text = font.render(stat, True, THEME["text_primary"])
            surface.blit(stat_text, (panel_x + 15, y))
            y += 25

        # Buttons
        y += 20

        # Pause/Resume button
        pause_button = pygame.Rect(panel_x + 15, y, panel_width - 30, 40)
        pause_text = "Resume" if building.is_paused else "Pause"
        self.render_button(surface, pause_button, pause_text, THEME["accent_blue"])
        y += 50

        # Delete button
        delete_button = pygame.Rect(panel_x + 15, y, panel_width - 30, 40)
        self.render_button(surface, delete_button, "Delete Building", THEME["accent_red"])

        return {
            "close_button": close_button,
            "pause_button": pause_button,
            "delete_button": delete_button,
        }

    def render_notifications(self, surface, dt):
        """Render notification toasts"""
        y = TOP_BAR_HEIGHT + 20

        for notification in self.notification_queue[:]:
            # Update lifetime
            notification["lifetime"] -= dt
            if notification["lifetime"] <= 0:
                self.notification_queue.remove(notification)
                continue

            # Render notification
            text = notification["text"]
            color = notification.get("color", THEME["accent_green"])

            # Background
            font = pygame.font.SysFont("Arial", 16, bold=True)
            text_surface = font.render(text, True, (255, 255, 255))
            padding = 15

            notif_width = text_surface.get_width() + padding * 2
            notif_height = text_surface.get_height() + padding * 2
            notif_x = (SCREEN_WIDTH - notif_width) / 2

            # Fade out in last 0.5 seconds
            alpha = min(255, int(notification["lifetime"] / 0.5 * 255))
            notif_surface = pygame.Surface((notif_width, notif_height))
            notif_surface.set_alpha(alpha)
            notif_surface.fill(color)

            surface.blit(notif_surface, (notif_x, y))

            # Border
            notif_rect = pygame.Rect(notif_x, y, notif_width, notif_height)
            pygame.draw.rect(surface, (255, 255, 255), notif_rect, 2, border_radius=8)

            # Text
            text_pos = (notif_x + padding, y + padding)
            surface.blit(text_surface, text_pos)

            y += notif_height + 10

    def add_notification(self, text, color=None, lifetime=3.0):
        """Add a notification toast"""
        if color is None:
            color = THEME["accent_green"]

        self.notification_queue.append({
            "text": text,
            "color": color,
            "lifetime": lifetime,
        })

    def render_tooltip(self, surface, mouse_pos):
        """Render tooltip at mouse position"""
        if not self.tooltip_text:
            return

        font = pygame.font.SysFont("Arial", 14)
        lines = self.tooltip_text.split("\n")

        # Calculate size
        max_width = 0
        total_height = 0
        line_surfaces = []

        for line in lines:
            line_surface = font.render(line, True, (255, 255, 255))
            line_surfaces.append(line_surface)
            max_width = max(max_width, line_surface.get_width())
            total_height += line_surface.get_height() + 2

        padding = 10
        tooltip_width = max_width + padding * 2
        tooltip_height = total_height + padding * 2

        # Position near mouse
        tooltip_x = mouse_pos[0] + 15
        tooltip_y = mouse_pos[1] + 15

        # Keep on screen
        if tooltip_x + tooltip_width > SCREEN_WIDTH:
            tooltip_x = mouse_pos[0] - tooltip_width - 15
        if tooltip_y + tooltip_height > SCREEN_HEIGHT:
            tooltip_y = mouse_pos[1] - tooltip_height - 15

        # Background
        tooltip_rect = pygame.Rect(tooltip_x, tooltip_y, tooltip_width, tooltip_height)
        pygame.draw.rect(surface, (40, 40, 60), tooltip_rect, border_radius=5)
        pygame.draw.rect(surface, (100, 150, 255), tooltip_rect, 2, border_radius=5)

        # Text
        y = tooltip_y + padding
        for line_surface in line_surfaces:
            surface.blit(line_surface, (tooltip_x + padding, y))
            y += line_surface.get_height() + 2

    def set_tooltip(self, text):
        """Set tooltip text"""
        self.tooltip_text = text

    def clear_tooltip(self):
        """Clear tooltip"""
        self.tooltip_text = None
