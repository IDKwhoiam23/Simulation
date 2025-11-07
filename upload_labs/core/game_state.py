"""
Global game state manager
"""

import time
from datetime import datetime


class GameState:
    """Central game state - all important data lives here"""

    def __init__(self):
        # Currencies
        self.money = 1000.0
        self.gems = 0
        self.research_points = 0.0
        self.prestige_points = 0
        self.lifetime_money = 0.0

        # Crypto Holdings
        self.crypto_wallets = {
            "bitcoin": 0.0,
            "ethereum": 0.0,
            "litecoin": 0.0,
            "dogecoin": 0.0,
        }

        # World State
        self.current_screen = "world"  # "world", "menu", "tech_tree", etc.
        self.placed_buildings = []
        self.connections = []

        # Unlock States
        self.unlocked_techs = {"basic_networking"}  # Start with basic tech
        self.unlocked_buildings = set()
        self.unlocked_hotbars = []
        self.unlocked_crypto = {"bitcoin"}  # Start with BTC unlocked

        # Upgrade Levels (upgrade_id -> level)
        self.global_upgrades = {}
        self.prestige_upgrades = {}
        self.gem_upgrades = {}

        # Challenges
        self.daily_challenges = []
        self.weekly_challenges = []
        self.completed_challenges_today = set()
        self.completed_challenges_week = set()
        self.challenge_reset_day = datetime.now().date()
        self.challenge_reset_week = datetime.now().isocalendar()[1]  # Week number

        # UI State
        self.selected_building_type = None  # Building ID for placement
        self.selected_building_instance = None  # Placed building being edited
        self.active_panel = None
        self.notification_queue = []
        self.hotbar_selection = None

        # Statistics
        self.total_buildings_built = 0
        self.total_files_processed = 0
        self.total_connections_made = 0
        self.total_crypto_sold = 0.0
        self.perfect_sells = 0
        self.playtime = 0.0
        self.prestige_count = 0
        self.total_money_collected = 0.0

        # Settings
        self.master_volume = 1.0
        self.sfx_volume = 1.0
        self.music_volume = 0.5

        # Save info
        self.last_save_time = time.time()
        self.save_slot = 0

        # Camera
        self.camera_x = 0
        self.camera_y = 0
        self.camera_zoom = 1.0

    def add_money(self, amount):
        """Add money and track lifetime earnings"""
        if amount > 0:
            self.money += amount
            self.lifetime_money += amount
            self.total_money_collected += amount

    def can_afford(self, cost):
        """Check if player can afford something"""
        return self.money >= cost

    def spend_money(self, cost):
        """Spend money if affordable"""
        if self.can_afford(cost):
            self.money -= cost
            return True
        return False

    def add_gems(self, amount):
        """Add gems"""
        self.gems += amount

    def can_afford_gems(self, cost):
        """Check if player can afford gem cost"""
        return self.gems >= cost

    def spend_gems(self, cost):
        """Spend gems if affordable"""
        if self.can_afford_gems(cost):
            self.gems -= cost
            return True
        return False

    def add_research(self, amount):
        """Add research points"""
        self.research_points += amount

    def can_afford_research(self, cost):
        """Check if player can afford research cost"""
        return self.research_points >= cost

    def spend_research(self, cost):
        """Spend research points if affordable"""
        if self.can_afford_research(cost):
            self.research_points -= cost
            return True
        return False

    def unlock_tech(self, tech_id):
        """Unlock a technology"""
        self.unlocked_techs.add(tech_id)

    def is_tech_unlocked(self, tech_id):
        """Check if tech is unlocked"""
        return tech_id in self.unlocked_techs

    def get_upgrade_level(self, upgrade_id, upgrade_type="global"):
        """Get current level of an upgrade"""
        if upgrade_type == "global":
            return self.global_upgrades.get(upgrade_id, 0)
        elif upgrade_type == "prestige":
            return self.prestige_upgrades.get(upgrade_id, 0)
        elif upgrade_type == "gem":
            return self.gem_upgrades.get(upgrade_id, 0)
        return 0

    def set_upgrade_level(self, upgrade_id, level, upgrade_type="global"):
        """Set upgrade level"""
        if upgrade_type == "global":
            self.global_upgrades[upgrade_id] = level
        elif upgrade_type == "prestige":
            self.prestige_upgrades[upgrade_id] = level
        elif upgrade_type == "gem":
            self.gem_upgrades[upgrade_id] = level

    def increment_upgrade(self, upgrade_id, upgrade_type="global"):
        """Increment upgrade level by 1"""
        current = self.get_upgrade_level(upgrade_id, upgrade_type)
        self.set_upgrade_level(upgrade_id, current + 1, upgrade_type)

    def to_dict(self):
        """Convert state to dictionary for saving"""
        return {
            "version": "1.0.0",
            "save_time": time.time(),

            # Currencies
            "money": self.money,
            "gems": self.gems,
            "research_points": self.research_points,
            "prestige_points": self.prestige_points,
            "lifetime_money": self.lifetime_money,

            # Crypto
            "crypto_wallets": self.crypto_wallets.copy(),

            # Buildings (will be serialized separately)
            "buildings": [b.to_dict() for b in self.placed_buildings],
            "connections": [c.to_dict() for c in self.connections],

            # Unlocks
            "unlocked_techs": list(self.unlocked_techs),
            "unlocked_buildings": list(self.unlocked_buildings),
            "unlocked_crypto": list(self.unlocked_crypto),

            # Upgrades
            "global_upgrades": self.global_upgrades.copy(),
            "prestige_upgrades": self.prestige_upgrades.copy(),
            "gem_upgrades": self.gem_upgrades.copy(),

            # Challenges
            "completed_challenges_today": list(self.completed_challenges_today),
            "completed_challenges_week": list(self.completed_challenges_week),
            "challenge_reset_day": str(self.challenge_reset_day),
            "challenge_reset_week": self.challenge_reset_week,

            # Statistics
            "total_buildings_built": self.total_buildings_built,
            "total_files_processed": self.total_files_processed,
            "total_connections_made": self.total_connections_made,
            "total_crypto_sold": self.total_crypto_sold,
            "perfect_sells": self.perfect_sells,
            "playtime": self.playtime,
            "prestige_count": self.prestige_count,
            "total_money_collected": self.total_money_collected,

            # Settings
            "master_volume": self.master_volume,
            "sfx_volume": self.sfx_volume,
            "music_volume": self.music_volume,

            # Camera
            "camera_x": self.camera_x,
            "camera_y": self.camera_y,
            "camera_zoom": self.camera_zoom,
        }

    def from_dict(self, data):
        """Load state from dictionary"""
        # Currencies
        self.money = data.get("money", 1000.0)
        self.gems = data.get("gems", 0)
        self.research_points = data.get("research_points", 0.0)
        self.prestige_points = data.get("prestige_points", 0)
        self.lifetime_money = data.get("lifetime_money", 0.0)

        # Crypto
        self.crypto_wallets = data.get("crypto_wallets", {
            "bitcoin": 0.0,
            "ethereum": 0.0,
            "litecoin": 0.0,
            "dogecoin": 0.0,
        })

        # Unlocks
        self.unlocked_techs = set(data.get("unlocked_techs", ["basic_networking"]))
        self.unlocked_buildings = set(data.get("unlocked_buildings", []))
        self.unlocked_crypto = set(data.get("unlocked_crypto", ["bitcoin"]))

        # Upgrades
        self.global_upgrades = data.get("global_upgrades", {})
        self.prestige_upgrades = data.get("prestige_upgrades", {})
        self.gem_upgrades = data.get("gem_upgrades", {})

        # Challenges
        self.completed_challenges_today = set(data.get("completed_challenges_today", []))
        self.completed_challenges_week = set(data.get("completed_challenges_week", []))

        # Statistics
        self.total_buildings_built = data.get("total_buildings_built", 0)
        self.total_files_processed = data.get("total_files_processed", 0)
        self.total_connections_made = data.get("total_connections_made", 0)
        self.total_crypto_sold = data.get("total_crypto_sold", 0.0)
        self.perfect_sells = data.get("perfect_sells", 0)
        self.playtime = data.get("playtime", 0.0)
        self.prestige_count = data.get("prestige_count", 0)
        self.total_money_collected = data.get("total_money_collected", 0.0)

        # Settings
        self.master_volume = data.get("master_volume", 1.0)
        self.sfx_volume = data.get("sfx_volume", 1.0)
        self.music_volume = data.get("music_volume", 0.5)

        # Camera
        self.camera_x = data.get("camera_x", 0)
        self.camera_y = data.get("camera_y", 0)
        self.camera_zoom = data.get("camera_zoom", 1.0)

        # Buildings and connections will be loaded separately
        self.last_save_time = data.get("save_time", time.time())


# Global game state instance
game_state = GameState()
