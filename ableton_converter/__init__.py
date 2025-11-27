"""
Ableton ADG Backwards Compatibility Converter

Convert Ableton Live 12 .adg files to Live 11 format.
"""

__version__ = "0.1.0"

from .converter import convert_adg, ADGConverter

__all__ = ["convert_adg", "ADGConverter", "__version__"]
