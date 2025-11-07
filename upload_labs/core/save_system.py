"""
Save and load system
"""

import json
import os
import shutil
from datetime import datetime
from entities.building import Building
from entities.connection import Connection


SAVE_DIR = "saves"
SAVE_SLOTS = 3


def ensure_save_dir():
    """Create saves directory if it doesn't exist"""
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)


def get_save_path(slot):
    """Get save file path for slot"""
    ensure_save_dir()
    return os.path.join(SAVE_DIR, f"save_slot_{slot}.json")


def save_exists(slot):
    """Check if save exists in slot"""
    return os.path.exists(get_save_path(slot))


def get_save_info(slot):
    """Get info about a save (for displaying in menu)"""
    if not save_exists(slot):
        return None

    try:
        with open(get_save_path(slot), 'r') as f:
            data = json.load(f)

        return {
            "slot": slot,
            "save_time": data.get("save_time", 0),
            "money": data.get("money", 0),
            "prestige_count": data.get("prestige_count", 0),
            "playtime": data.get("playtime", 0),
            "buildings": len(data.get("buildings", [])),
        }
    except Exception as e:
        print(f"Error reading save slot {slot}: {e}")
        return None


def save_game(game_state, slot):
    """
    Save game to slot

    Returns:
        bool: True if successful, False otherwise
    """
    ensure_save_dir()

    try:
        save_path = get_save_path(slot)
        temp_path = save_path + ".tmp"

        # Convert game state to dictionary
        data = game_state.to_dict()
        data["save_slot"] = slot

        # Write to temporary file first
        with open(temp_path, 'w') as f:
            json.dump(data, f, indent=2)

        # If successful, rename to actual save file (atomic operation)
        if os.path.exists(save_path):
            # Backup old save
            backup_path = save_path + ".backup"
            shutil.copy2(save_path, backup_path)

        os.replace(temp_path, save_path)

        print(f"Game saved to slot {slot}")
        return True

    except Exception as e:
        print(f"Failed to save game: {e}")
        return False


def load_game(game_state, slot):
    """
    Load game from slot

    Returns:
        bool: True if successful, False otherwise
    """
    if not save_exists(slot):
        print(f"No save exists in slot {slot}")
        return False

    try:
        save_path = get_save_path(slot)

        with open(save_path, 'r') as f:
            data = json.load(f)

        # Validate version
        version = data.get("version", "0.0.0")
        if version != "1.0.0":
            print(f"Warning: Save version {version} may be incompatible")
            # Could implement migration here

        # Load basic state
        game_state.from_dict(data)

        # Load buildings
        game_state.placed_buildings = []
        for building_data in data.get("buildings", []):
            building = Building.from_dict(building_data)
            game_state.placed_buildings.append(building)

        # Create building lookup for connections
        building_lookup = {b.id: b for b in game_state.placed_buildings}

        # Load connections
        game_state.connections = []
        for conn_data in data.get("connections", []):
            connection = Connection.from_dict(conn_data, building_lookup)
            if connection and connection.is_valid():
                game_state.connections.append(connection)

        # Calculate offline earnings
        calculate_offline_earnings(game_state, data.get("save_time", 0))

        print(f"Game loaded from slot {slot}")
        return True

    except Exception as e:
        print(f"Failed to load game: {e}")
        import traceback
        traceback.print_exc()
        return False


def calculate_offline_earnings(game_state, last_save_time):
    """Calculate and award offline earnings"""
    import time

    if last_save_time == 0:
        return

    time_offline = time.time() - last_save_time

    # Only give offline earnings if player was offline for more than 5 minutes
    if time_offline < 300:  # 5 minutes
        return

    # Calculate income per second (simplified - just use 10% of current money as base)
    # In a real implementation, this would calculate actual production
    base_income = game_state.money * 0.001  # 0.1% per second

    # Offline rate (default 10%)
    offline_rate = 0.10

    # Gem upgrade can increase this
    offline_upgrade_level = game_state.get_upgrade_level("offline_earnings", "gem")
    if offline_upgrade_level > 0:
        offline_rate += offline_upgrade_level * 0.10

    # Cap at 8 hours
    time_capped = min(time_offline, 28800)  # 8 hours

    # Calculate earnings
    offline_earnings = base_income * time_capped * offline_rate

    if offline_earnings > 0:
        game_state.add_money(offline_earnings)
        print(f"Offline earnings: ${offline_earnings:.2f} ({time_capped/3600:.1f} hours)")
        # Game will show this in a popup


def delete_save(slot):
    """Delete save in slot"""
    if not save_exists(slot):
        return False

    try:
        os.remove(get_save_path(slot))
        print(f"Save slot {slot} deleted")
        return True
    except Exception as e:
        print(f"Failed to delete save: {e}")
        return False


def create_new_game(game_state, slot):
    """Create a new game in slot"""
    # Reset game state to defaults
    game_state.__init__()
    game_state.save_slot = slot

    # Save immediately
    return save_game(game_state, slot)
