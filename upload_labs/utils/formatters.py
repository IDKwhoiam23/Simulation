"""
Number formatting utilities for big numbers
"""

NUMBER_SUFFIXES = [
    "",      # 1-999
    "K",     # Thousand
    "M",     # Million
    "B",     # Billion
    "T",     # Trillion
    "Qa",    # Quadrillion
    "Qi",    # Quintillion
    "Sx",    # Sextillion
    "Sp",    # Septillion
    "Oc",    # Octillion
    "No",    # Nonillion
    "Dc",    # Decillion
    "Ud",    # Undecillion
    "Dd",    # Duodecillion
    "Td",    # Tredecillion
    "Qad",   # Quattuordecillion
    "Qid",   # Quindecillion
    "Sxd",   # Sexdecillion
    "Spd",   # Septendecillion
    "Od",    # Octodecillion
    "Nd",    # Novemdecillion
    "Vg",    # Vigintillion
]


def format_number(value, decimals=2):
    """
    Format number with appropriate suffix

    Examples:
        1000 → "1.00K"
        1500000 → "1.50M"
        1234567890 → "1.23B"
    """
    if value == 0:
        return "0"

    if abs(value) < 1000:
        if value == int(value):
            return f"{int(value)}"
        return f"{value:.1f}"

    magnitude = 0
    working_value = abs(value)

    while working_value >= 1000 and magnitude < len(NUMBER_SUFFIXES) - 1:
        working_value /= 1000
        magnitude += 1

    suffix = NUMBER_SUFFIXES[magnitude]

    # Adjust decimal places based on size
    if working_value >= 100:
        formatted = f"{working_value:.0f}"
    elif working_value >= 10:
        formatted = f"{working_value:.1f}"
    else:
        formatted = f"{working_value:.{decimals}f}"

    # Add negative sign if needed
    if value < 0:
        formatted = "-" + formatted

    return f"{formatted}{suffix}"


def format_money(value):
    """Format as currency"""
    return f"${format_number(value)}"


def format_rate(value):
    """Format as rate (per second)"""
    return f"{format_number(value)}/s"


def format_crypto(value, decimals=4):
    """Format crypto with more precision"""
    if abs(value) < 0.01:
        return f"{value:.8f}"
    elif abs(value) < 1:
        return f"{value:.{decimals}f}"
    else:
        return f"{value:.2f}"


def format_time(seconds):
    """Format time duration"""
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}h {minutes}m"


def format_percentage(value, decimals=1):
    """Format as percentage"""
    return f"{value * 100:.{decimals}f}%"


class AnimatedNumber:
    """Animated number that smoothly transitions to target value"""
    def __init__(self, initial_value=0):
        self.current = float(initial_value)
        self.target = float(initial_value)
        self.speed = 2.0  # Seconds to reach target

    def set_target(self, new_target):
        """Set new target value"""
        self.target = float(new_target)

    def update(self, dt):
        """Update animation"""
        if abs(self.current - self.target) < 0.01:
            self.current = self.target
            return

        diff = self.target - self.current
        self.current += diff * (dt / self.speed)

    def get_value(self):
        """Get current value"""
        return self.current

    def get_formatted(self, formatter=format_number):
        """Get formatted current value"""
        return formatter(self.current)
