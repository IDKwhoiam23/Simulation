"""
Building entity class
"""

import uuid
from config.buildings import BUILDINGS
from config.settings import FILE_BASE_VALUES


class Building:
    """A placed building instance"""

    def __init__(self, building_id, grid_x, grid_y):
        self.id = str(uuid.uuid4())  # Unique instance ID
        self.building_id = building_id  # Type of building
        self.grid_x = grid_x
        self.grid_y = grid_y

        # Get building definition
        self.definition = BUILDINGS[building_id]

        # Building state
        self.is_active = True
        self.is_paused = False
        self.processing_progress = 0.0
        self.stored_money = 0.0  # For collectors

        # Buffers for inputs/outputs
        self.input_buffers = {}  # {connection_id: amount}
        self.output_buffers = {}  # {resource_type: amount}

        # Tier/level (for upgradeable buildings)
        self.tier = self.definition.get("tier", 1)

        # Statistics
        self.total_processed = 0
        self.uptime = 0.0

    @property
    def name(self):
        return self.definition["name"]

    @property
    def category(self):
        return self.definition["category"]

    @property
    def size(self):
        """(width, height) in grid cells"""
        return self.definition["size"]

    @property
    def components(self):
        return self.definition.get("components", {})

    @property
    def inputs(self):
        return self.components.get("inputs", [])

    @property
    def outputs(self):
        return self.components.get("outputs", [])

    @property
    def processing_time(self):
        return self.components.get("processing_time", 0)

    @property
    def requires_manual_collect(self):
        return self.components.get("manual_collect", False)

    @property
    def storage_capacity(self):
        return self.components.get("storage", 0)

    def get_screen_rect(self, grid_size):
        """Get screen rectangle for this building"""
        width, height = self.size
        return {
            "x": self.grid_x * grid_size,
            "y": self.grid_y * grid_size,
            "width": width * grid_size,
            "height": height * grid_size,
        }

    def get_center_pos(self, grid_size):
        """Get center position in screen coordinates"""
        rect = self.get_screen_rect(grid_size)
        return (
            rect["x"] + rect["width"] / 2,
            rect["y"] + rect["height"] / 2
        )

    def get_input_port_pos(self, input_index, grid_size):
        """Get position of input port for connections"""
        rect = self.get_screen_rect(grid_size)
        # Inputs on left side, evenly spaced
        num_inputs = len(self.inputs)
        if num_inputs == 0:
            return (rect["x"], rect["y"] + rect["height"] / 2)

        spacing = rect["height"] / (num_inputs + 1)
        return (
            rect["x"],
            rect["y"] + spacing * (input_index + 1)
        )

    def get_output_port_pos(self, output_index, grid_size):
        """Get position of output port for connections"""
        rect = self.get_screen_rect(grid_size)
        # Outputs on right side, evenly spaced
        num_outputs = len(self.outputs)
        if num_outputs == 0:
            return (rect["x"] + rect["width"], rect["y"] + rect["height"] / 2)

        spacing = rect["height"] / (num_outputs + 1)
        return (
            rect["x"] + rect["width"],
            rect["y"] + spacing * (output_index + 1)
        )

    def can_process(self):
        """Check if building has required inputs to process"""
        if self.is_paused or not self.is_active:
            return False

        # Producers (no inputs) can always process
        if len(self.inputs) == 0:
            return True

        # Check if all required inputs are available
        for input_comp in self.inputs:
            resource_type = input_comp["type"]
            required_rate = input_comp["rate"]

            # Check if we have input connections providing this resource
            has_input = False
            for buffer_type, amount in self.input_buffers.items():
                if buffer_type == resource_type or resource_type == "file_any":
                    if amount >= required_rate * 0.1:  # Need at least 10% of rate
                        has_input = True
                        break

            if not has_input:
                return False

        return True

    def update(self, dt, game_state):
        """Update building logic"""
        if not self.is_active or self.is_paused:
            return

        # Update uptime
        self.uptime += dt

        # Producers (network hubs, miners, etc.)
        if len(self.inputs) == 0:
            self.produce_resources(dt, game_state)
            return

        # Processors
        if self.processing_time > 0:
            if self.can_process():
                self.processing_progress += dt
                if self.processing_progress >= self.processing_time:
                    self.complete_processing(game_state)
                    self.processing_progress = 0.0
            else:
                # Reset progress if inputs run out
                self.processing_progress = max(0, self.processing_progress - dt * 0.5)

    def produce_resources(self, dt, game_state):
        """Produce resources (for producers with no inputs)"""
        for output in self.outputs:
            resource_type = output["type"]
            base_rate = output["rate"]

            # Apply upgrades and multipliers
            rate = base_rate * self.get_production_multiplier(resource_type, game_state)

            # Add to output buffer
            if resource_type not in self.output_buffers:
                self.output_buffers[resource_type] = 0.0

            self.output_buffers[resource_type] += rate * dt

    def complete_processing(self, game_state):
        """Complete one processing cycle"""
        # Consume inputs
        for input_comp in self.inputs:
            resource_type = input_comp["type"]
            required = input_comp["rate"]

            # Find and consume from input buffers
            for buffer_type in list(self.input_buffers.keys()):
                if buffer_type == resource_type or resource_type == "file_any":
                    consumed = min(self.input_buffers[buffer_type], required)
                    self.input_buffers[buffer_type] -= consumed
                    required -= consumed
                    if self.input_buffers[buffer_type] <= 0:
                        del self.input_buffers[buffer_type]
                    if required <= 0:
                        break

        # Produce outputs
        for output in self.outputs:
            resource_type = output["type"]
            amount = output["rate"]

            # Apply value multiplier if it's a file
            if "value_mult" in output:
                # Store the value multiplier with the resource
                pass

            # Special handling for money output (uploaders)
            if resource_type == "money":
                # Calculate value from files being uploaded
                value = self.calculate_upload_value(game_state)
                if self.requires_manual_collect:
                    self.stored_money += value
                else:
                    game_state.add_money(value)
            else:
                # Regular resource production
                if resource_type not in self.output_buffers:
                    self.output_buffers[resource_type] = 0.0
                self.output_buffers[resource_type] += amount

        # Update statistics
        self.total_processed += 1
        game_state.total_files_processed += 1

    def calculate_upload_value(self, game_state):
        """Calculate money value when uploading files"""
        # Base value depends on file type
        # This is simplified - real version would track file types through the chain
        base_value = 10.0  # Default

        # Apply global upgrades
        multiplier = 1.0

        # Check for file value upgrades
        for upgrade_id in ["text_value", "image_value", "audio_value", "video_value"]:
            level = game_state.get_upgrade_level(upgrade_id, "global")
            if level > 0:
                # Each level doubles the value for that file type
                multiplier *= (1.0 + level)

        return base_value * multiplier

    def get_production_multiplier(self, resource_type, game_state):
        """Get production multiplier from upgrades"""
        multiplier = 1.0

        # Bandwidth upgrades
        if resource_type in ["bandwidth_down", "bandwidth_up"]:
            upgrade_id = "download_speed" if "down" in resource_type else "upload_speed"
            level = game_state.get_upgrade_level(upgrade_id, "global")
            multiplier *= (1.0 + level * 0.5)  # +50% per level

        # Prestige multiplier
        prestige_level = game_state.get_upgrade_level("prestige_income", "prestige")
        multiplier *= (1.0 + prestige_level * 0.25)

        # Gem multiplier
        gem_level = game_state.get_upgrade_level("gem_income", "gem")
        multiplier *= (1.0 + gem_level * 0.5)

        return multiplier

    def collect_money(self, game_state):
        """Manually collect stored money (for collectors)"""
        if self.stored_money > 0:
            game_state.add_money(self.stored_money)
            collected = self.stored_money
            self.stored_money = 0.0
            return collected
        return 0.0

    def toggle_pause(self):
        """Pause/unpause building"""
        self.is_paused = not self.is_paused

    def to_dict(self):
        """Serialize to dictionary"""
        return {
            "id": self.id,
            "building_id": self.building_id,
            "grid_x": self.grid_x,
            "grid_y": self.grid_y,
            "is_active": self.is_active,
            "is_paused": self.is_paused,
            "processing_progress": self.processing_progress,
            "stored_money": self.stored_money,
            "tier": self.tier,
            "total_processed": self.total_processed,
            "uptime": self.uptime,
        }

    @staticmethod
    def from_dict(data):
        """Deserialize from dictionary"""
        building = Building(
            data["building_id"],
            data["grid_x"],
            data["grid_y"]
        )
        building.id = data["id"]
        building.is_active = data.get("is_active", True)
        building.is_paused = data.get("is_paused", False)
        building.processing_progress = data.get("processing_progress", 0.0)
        building.stored_money = data.get("stored_money", 0.0)
        building.tier = data.get("tier", 1)
        building.total_processed = data.get("total_processed", 0)
        building.uptime = data.get("uptime", 0.0)
        return building
