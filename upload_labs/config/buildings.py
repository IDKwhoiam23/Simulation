"""
Building definitions for Upload Labs
"""

from config.settings import BUILDING_SIZES

# Building component types
COMPONENT_TYPES = {
    # Producers
    "bandwidth_producer": "Produces download/upload bandwidth",
    "file_downloader": "Downloads files using bandwidth",
    "crypto_miner": "Mines cryptocurrency",

    # Processors
    "data_processor": "Processes files to increase value",
    "file_scanner": "Scans files for corruption",
    "file_repairer": "Repairs corrupted files",

    # Uploaders/Collectors
    "file_uploader": "Uploads files for money",
    "money_collector": "Collects money streams",

    # Research
    "research_generator": "Converts money to research points",
}

# All building definitions
BUILDINGS = {
    # ===== INFRASTRUCTURE =====
    "network_mk1": {
        "id": "network_mk1",
        "name": "Network Hub Mk.1",
        "category": "infrastructure",
        "size": BUILDING_SIZES["2x2"],
        "cost": 0,  # Free starter building
        "components": {
            "outputs": [
                {"type": "bandwidth_down", "rate": 1.31, "label": "Download"},
                {"type": "bandwidth_up", "rate": 1.31, "label": "Upload"},
            ]
        },
        "description": "Basic network infrastructure. Provides download and upload bandwidth.",
        "unlock_tech": "basic_networking",
        "max_placeable": 1,  # Only 1 by default, gem upgrade increases this
    },

    "network_mk2": {
        "id": "network_mk2",
        "name": "Network Hub Mk.2",
        "category": "infrastructure",
        "size": BUILDING_SIZES["2x2"],
        "cost": 5000,
        "components": {
            "outputs": [
                {"type": "bandwidth_down", "rate": 6.55, "label": "Download"},
                {"type": "bandwidth_up", "rate": 6.55, "label": "Upload"},
            ]
        },
        "description": "Advanced network. 5x bandwidth of Mk.1",
        "unlock_tech": "network_optimization",
        "max_placeable": 1,
    },

    "network_mk3": {
        "id": "network_mk3",
        "name": "Network Hub Mk.3",
        "category": "infrastructure",
        "size": BUILDING_SIZES["2x2"],
        "cost": 50000,
        "components": {
            "outputs": [
                {"type": "bandwidth_down", "rate": 32.75, "label": "Download"},
                {"type": "bandwidth_up", "rate": 32.75, "label": "Upload"},
            ]
        },
        "description": "Mega network. 25x bandwidth of Mk.1",
        "unlock_tech": "mega_infrastructure",
        "max_placeable": 1,
    },

    # ===== DOWNLOADERS =====
    "text_downloader": {
        "id": "text_downloader",
        "name": "Text Downloader",
        "category": "downloader",
        "size": BUILDING_SIZES["1x2"],
        "cost": 50,
        "components": {
            "inputs": [
                {"type": "bandwidth_down", "rate": 1.31, "label": "Bandwidth"},
            ],
            "outputs": [
                {"type": "file_text", "rate": 1.0, "label": "Raw Text"},
            ],
            "processing_time": 1.0,
        },
        "description": "Downloads text files. Low bandwidth usage, low value.",
        "unlock_tech": "basic_networking",
        "tier": 1,
    },

    "image_downloader": {
        "id": "image_downloader",
        "name": "Image Downloader",
        "category": "downloader",
        "size": BUILDING_SIZES["1x2"],
        "cost": 200,
        "components": {
            "inputs": [
                {"type": "bandwidth_down", "rate": 2.62, "label": "Bandwidth"},
            ],
            "outputs": [
                {"type": "file_image", "rate": 1.0, "label": "Raw Images"},
            ],
            "processing_time": 1.5,
        },
        "description": "Downloads image files. Medium bandwidth, 5x text value.",
        "unlock_tech": "image_processing",
        "tier": 1,
    },

    "audio_downloader": {
        "id": "audio_downloader",
        "name": "Audio Downloader",
        "category": "downloader",
        "size": BUILDING_SIZES["1x2"],
        "cost": 1000,
        "components": {
            "inputs": [
                {"type": "bandwidth_down", "rate": 6.55, "label": "Bandwidth"},
            ],
            "outputs": [
                {"type": "file_audio", "rate": 1.0, "label": "Raw Audio"},
            ],
            "processing_time": 2.0,
        },
        "description": "Downloads audio files. High bandwidth, 25x text value.",
        "unlock_tech": "audio_processing",
        "tier": 1,
    },

    "video_downloader": {
        "id": "video_downloader",
        "name": "Video Downloader",
        "category": "downloader",
        "size": BUILDING_SIZES["2x2"],
        "cost": 5000,
        "components": {
            "inputs": [
                {"type": "bandwidth_down", "rate": 13.1, "label": "Bandwidth"},
            ],
            "outputs": [
                {"type": "file_video", "rate": 1.0, "label": "Raw Video"},
            ],
            "processing_time": 3.0,
        },
        "description": "Downloads video files. Very high bandwidth, 100x text value.",
        "unlock_tech": "video_processing",
        "tier": 1,
    },

    # ===== PROCESSORS =====
    "data_processor": {
        "id": "data_processor",
        "name": "Data Processor",
        "category": "processor",
        "size": BUILDING_SIZES["1x2"],
        "cost": 150,
        "components": {
            "inputs": [
                {"type": "file_any", "rate": 1.0, "label": "Raw Files"},
            ],
            "outputs": [
                {"type": "file_processed", "rate": 1.0, "label": "Processed", "value_mult": 1.5},
            ],
            "processing_time": 0.8,
        },
        "description": "Processes files to increase value by 50%.",
        "unlock_tech": "data_processing",
    },

    "file_scanner": {
        "id": "file_scanner",
        "name": "File Scanner",
        "category": "quality",
        "size": BUILDING_SIZES["1x2"],
        "cost": 500,
        "components": {
            "inputs": [
                {"type": "file_any", "rate": 1.0, "label": "Files"},
            ],
            "outputs": [
                {"type": "file_verified", "rate": 0.8, "label": "Verified", "value_mult": 2.0},
                {"type": "file_corrupted", "rate": 0.2, "label": "Corrupted", "value_mult": 0.1},
            ],
            "processing_time": 1.0,
        },
        "description": "Scans files: 80% verified (2x value), 20% corrupted (0.1x value).",
        "unlock_tech": "quality_assurance",
    },

    "file_repairer": {
        "id": "file_repairer",
        "name": "File Repairer",
        "category": "quality",
        "size": BUILDING_SIZES["1x2"],
        "cost": 800,
        "components": {
            "inputs": [
                {"type": "file_corrupted", "rate": 1.0, "label": "Corrupted"},
            ],
            "outputs": [
                {"type": "file_repaired", "rate": 0.9, "label": "Repaired", "value_mult": 1.8},
                # 10% are lost (no output)
            ],
            "processing_time": 2.0,
        },
        "description": "Repairs corrupted files: 90% success (1.8x value), 10% lost.",
        "unlock_tech": "error_correction",
    },

    # ===== UPLOADERS =====
    "basic_uploader": {
        "id": "basic_uploader",
        "name": "Basic Uploader",
        "category": "uploader",
        "size": BUILDING_SIZES["1x2"],
        "cost": 100,
        "components": {
            "inputs": [
                {"type": "bandwidth_up", "rate": 1.31, "label": "Bandwidth"},
                {"type": "file_any", "rate": 1.0, "label": "Files"},
            ],
            "outputs": [
                {"type": "money", "rate": 1.0, "label": "Money"},
            ],
            "processing_time": 1.0,
        },
        "description": "Uploads files and converts them to money.",
        "unlock_tech": "basic_networking",
    },

    "bulk_uploader": {
        "id": "bulk_uploader",
        "name": "Bulk Uploader",
        "category": "uploader",
        "size": BUILDING_SIZES["2x2"],
        "cost": 5000,
        "components": {
            "inputs": [
                {"type": "bandwidth_up", "rate": 6.55, "label": "Bandwidth"},
                {"type": "file_any", "rate": 1.0, "label": "Files 1"},
                {"type": "file_any", "rate": 1.0, "label": "Files 2"},
                {"type": "file_any", "rate": 1.0, "label": "Files 3"},
                {"type": "file_any", "rate": 1.0, "label": "Files 4"},
                {"type": "file_any", "rate": 1.0, "label": "Files 5"},
            ],
            "outputs": [
                {"type": "money", "rate": 1.0, "label": "Money", "value_mult": 1.2},  # +20% bonus
            ],
            "processing_time": 2.0,
        },
        "description": "Uploads 5 file streams at once with +20% bonus.",
        "unlock_tech": "bulk_processing",
    },

    # ===== COLLECTORS =====
    "collector_mk1": {
        "id": "collector_mk1",
        "name": "Collector Mk.1",
        "category": "collector",
        "size": BUILDING_SIZES["2x2"],
        "cost": 75,
        "components": {
            "inputs": [
                {"type": "money", "rate": 1.0, "label": "Stream 1"},
                {"type": "money", "rate": 1.0, "label": "Stream 2"},
                {"type": "money", "rate": 1.0, "label": "Stream 3"},
                {"type": "money", "rate": 1.0, "label": "Stream 4"},
                {"type": "money", "rate": 1.0, "label": "Stream 5"},
            ],
            "storage": 10000,  # Can store money before collection
            "manual_collect": True,  # Must click to collect
        },
        "description": "Collects money from 5 streams. Click to collect.",
        "unlock_tech": "basic_networking",
    },

    "collector_mk2": {
        "id": "collector_mk2",
        "name": "Collector Mk.2",
        "category": "collector",
        "size": BUILDING_SIZES["2x2"],
        "cost": 500,
        "components": {
            "inputs": [
                {"type": "money", "rate": 1.0, "label": "Stream 1"},
                {"type": "money", "rate": 1.0, "label": "Stream 2"},
                {"type": "money", "rate": 1.0, "label": "Stream 3"},
                {"type": "money", "rate": 1.0, "label": "Stream 4"},
                {"type": "money", "rate": 1.0, "label": "Stream 5"},
                {"type": "money", "rate": 1.0, "label": "Stream 6"},
                {"type": "money", "rate": 1.0, "label": "Stream 7"},
                {"type": "money", "rate": 1.0, "label": "Stream 8"},
                {"type": "money", "rate": 1.0, "label": "Stream 9"},
                {"type": "money", "rate": 1.0, "label": "Stream 10"},
            ],
            "storage": 50000,
            "manual_collect": True,
        },
        "description": "Collects money from 10 streams. Click to collect.",
        "unlock_tech": "automation_basics",
    },

    # ===== RESEARCH =====
    "research_lab": {
        "id": "research_lab",
        "name": "Research Lab",
        "category": "research",
        "size": BUILDING_SIZES["2x2"],
        "cost": 1000,
        "components": {
            "inputs": [
                {"type": "money", "rate": 100.0, "label": "Funding"},
            ],
            "outputs": [
                {"type": "research", "rate": 1.0, "label": "Research Points"},
            ],
            "processing_time": 1.0,
        },
        "description": "Converts $100/s into 1 RP/s. Expensive but necessary.",
        "unlock_tech": "research_fundamentals",
        "max_placeable": 3,
    },

    "advanced_research_facility": {
        "id": "advanced_research_facility",
        "name": "Advanced Research Facility",
        "category": "research",
        "size": BUILDING_SIZES["3x3"],
        "cost": 10000,
        "components": {
            "inputs": [
                {"type": "money", "rate": 500.0, "label": "Funding 1"},
                {"type": "money", "rate": 500.0, "label": "Funding 2"},
            ],
            "outputs": [
                {"type": "research", "rate": 5.0, "label": "Research Points"},
            ],
            "processing_time": 1.0,
        },
        "description": "Converts $1000/s into 5 RP/s. Very expensive!",
        "unlock_tech": "advanced_research",
        "max_placeable": 1,
    },

    # ===== CRYPTOCURRENCY =====
    "gpu_miner": {
        "id": "gpu_miner",
        "name": "GPU Mining Rig",
        "category": "crypto",
        "size": BUILDING_SIZES["1x2"],
        "cost": 2000,
        "components": {
            "outputs": [
                {"type": "crypto_bitcoin", "rate": 0.1, "label": "Bitcoin"},
            ],
            "processing_time": 10.0,  # 10s per coin
        },
        "description": "Mines Bitcoin slowly. Sell at market peaks for profit!",
        "unlock_tech": "cryptocurrency_mining",
    },

    "asic_miner": {
        "id": "asic_miner",
        "name": "ASIC Miner",
        "category": "crypto",
        "size": BUILDING_SIZES["2x2"],
        "cost": 10000,
        "components": {
            "outputs": [
                {"type": "crypto_any", "rate": 0.5, "label": "Cryptocurrency"},
            ],
            "processing_time": 2.0,  # 5x faster than GPU
        },
        "description": "Mines any unlocked crypto 5x faster than GPU.",
        "unlock_tech": "advanced_crypto",
    },
}


def get_building_count(game_state, building_id):
    """Count how many of a building type are placed"""
    count = 0
    for building in game_state.placed_buildings:
        if building.building_id == building_id:
            count += 1
    return count


def can_place_building(game_state, building_id):
    """Check if building can be placed (max limit check)"""
    definition = BUILDINGS.get(building_id)
    if not definition:
        return False

    max_placeable = definition.get("max_placeable", float('inf'))
    current_count = get_building_count(game_state, building_id)

    return current_count < max_placeable


def get_buildings_by_category(category):
    """Get all buildings in a category"""
    return {k: v for k, v in BUILDINGS.items() if v["category"] == category}


def get_unlocked_buildings(game_state):
    """Get all buildings the player has unlocked"""
    unlocked = []
    for building_id, definition in BUILDINGS.items():
        unlock_tech = definition.get("unlock_tech")
        if unlock_tech and unlock_tech in game_state.unlocked_techs:
            unlocked.append(building_id)
        elif not unlock_tech:  # No tech requirement
            unlocked.append(building_id)
    return unlocked
