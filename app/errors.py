"""
Reserved for custom exception types / handlers if you expand behavior later.
Left minimal to avoid over-engineering for this exercise.
"""

class ConfigError(RuntimeError):
    """Configuration is missing or invalid."""
    pass
