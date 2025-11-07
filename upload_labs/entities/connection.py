"""
Connection entity - links buildings together for resource flow
"""

import uuid


class Connection:
    """A connection between two buildings"""

    def __init__(self, from_building, to_building, from_output_index=0, to_input_index=0):
        self.id = str(uuid.uuid4())
        self.from_building = from_building  # Building instance
        self.to_building = to_building  # Building instance
        self.from_output_index = from_output_index
        self.to_input_index = to_input_index

        # Connection state
        self.is_active = True
        self.flow_animation_offset = 0.0  # For animated flow visualization

        # Statistics
        self.total_transferred = 0.0

    @property
    def resource_type(self):
        """Get the resource type being transferred"""
        if self.from_output_index < len(self.from_building.outputs):
            return self.from_building.outputs[self.from_output_index].get("type", "unknown")
        return "unknown"

    def get_start_pos(self, grid_size):
        """Get start position (output port of source building)"""
        return self.from_building.get_output_port_pos(self.from_output_index, grid_size)

    def get_end_pos(self, grid_size):
        """Get end position (input port of target building)"""
        return self.to_building.get_input_port_pos(self.to_input_index, grid_size)

    def update(self, dt, game_state):
        """Update connection (transfer resources)"""
        if not self.is_active:
            return

        # Update flow animation
        from config.settings import CONNECTION_SPEED
        self.flow_animation_offset += CONNECTION_SPEED * dt
        if self.flow_animation_offset > 50:  # Reset every 50 pixels
            self.flow_animation_offset = 0.0

        # Transfer resources from source to destination
        self.transfer_resources(dt, game_state)

    def transfer_resources(self, dt, game_state):
        """Transfer resources from output buffer to input buffer"""
        resource_type = self.resource_type

        # Check if source has resources in output buffer
        if resource_type not in self.from_building.output_buffers:
            return

        available = self.from_building.output_buffers[resource_type]
        if available <= 0:
            return

        # Get output rate
        if self.from_output_index < len(self.from_building.outputs):
            output_def = self.from_building.outputs[self.from_output_index]
            base_rate = output_def.get("rate", 1.0)
        else:
            base_rate = 1.0

        # Transfer rate (per second)
        # Can transfer up to 10x the production rate to avoid bottlenecks
        max_transfer = base_rate * 10.0 * dt

        # Calculate actual transfer amount
        transfer_amount = min(available, max_transfer)

        if transfer_amount > 0:
            # Remove from source
            self.from_building.output_buffers[resource_type] -= transfer_amount

            # Add to destination input buffer
            if resource_type not in self.to_building.input_buffers:
                self.to_building.input_buffers[resource_type] = 0.0

            self.to_building.input_buffers[resource_type] += transfer_amount

            # Track statistics
            self.total_transferred += transfer_amount

    def is_valid(self):
        """Check if connection is still valid (buildings exist and match)"""
        # Check if buildings still exist
        if not self.from_building or not self.to_building:
            return False

        # Check if output/input indices are valid
        if self.from_output_index >= len(self.from_building.outputs):
            return False

        if self.to_input_index >= len(self.to_building.inputs):
            return False

        # Check resource type compatibility
        output_type = self.resource_type
        input_def = self.to_building.inputs[self.to_input_index]
        input_type = input_def.get("type", "unknown")

        # Special case: "file_any" accepts any file type
        if input_type == "file_any" and output_type.startswith("file_"):
            return True

        # Special case: "crypto_any" accepts any crypto type
        if input_type == "crypto_any" and output_type.startswith("crypto_"):
            return True

        # Otherwise, types must match exactly
        return output_type == input_type

    def to_dict(self):
        """Serialize to dictionary"""
        return {
            "id": self.id,
            "from_building_id": self.from_building.id,
            "to_building_id": self.to_building.id,
            "from_output_index": self.from_output_index,
            "to_input_index": self.to_input_index,
            "is_active": self.is_active,
            "total_transferred": self.total_transferred,
        }

    @staticmethod
    def from_dict(data, building_lookup):
        """
        Deserialize from dictionary

        Args:
            data: Connection data dictionary
            building_lookup: Dict mapping building IDs to building instances
        """
        from_building = building_lookup.get(data["from_building_id"])
        to_building = building_lookup.get(data["to_building_id"])

        if not from_building or not to_building:
            return None  # Buildings don't exist anymore

        connection = Connection(
            from_building,
            to_building,
            data.get("from_output_index", 0),
            data.get("to_input_index", 0)
        )
        connection.id = data["id"]
        connection.is_active = data.get("is_active", True)
        connection.total_transferred = data.get("total_transferred", 0.0)

        return connection
