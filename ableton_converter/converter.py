"""
Core conversion logic for Ableton ADG files.

Converts Ableton Live 12 .adg files to Live 11 format by:
1. Updating version headers
2. Removing Live 12-only devices (Envelope Follower)
"""

import gzip
import re
from pathlib import Path
from typing import Optional, Union


class ADGConverter:
    """Converter for Ableton Live ADG files."""

    # Live 11 header replacement
    LIVE_11_HEADER = (
        '<Ableton MajorVersion="5" MinorVersion="11.0_11300" '
        'SchemaChangeCount="3" Creator="Ableton Live 11.3.21" '
        'Revision="5ac24cad7c51ea0671d49e6b4885371f15b57c1e">'
    )

    # Pattern to match Live 12 headers
    LIVE_12_HEADER_PATTERN = re.compile(
        r'<Ableton\s+MajorVersion="[^"]*"\s+MinorVersion="12[^"]*"\s+'
        r'SchemaChangeCount="[^"]*"\s+Creator="[^"]*"\s+Revision="[^"]*">'
    )

    # Pattern to match Envelope Follower device blocks
    ENVELOPE_FOLLOWER_PATTERN = re.compile(
        r'<AbletonDevicePreset Id="[^"]*">\s*'
        r'<OverwriteProtectionNumber[^/]*/>\s*'
        r'<Device>\s*'
        r'<MxDeviceAudioEffect[^>]*>.*?Envelope Follower.*?</MxDeviceAudioEffect>\s*'
        r'</Device>.*?</AbletonDevicePreset>',
        flags=re.DOTALL
    )

    def __init__(self):
        """Initialize the converter."""
        self._modifications = []

    @property
    def modifications(self) -> list:
        """Return list of modifications made during last conversion."""
        return self._modifications.copy()

    def convert(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None
    ) -> Path:
        """
        Convert a Live 12 ADG file to Live 11 format.

        Args:
            input_path: Path to the input .adg file
            output_path: Optional path for output file. If not provided,
                        creates input_live11.adg in the same directory.

        Returns:
            Path to the converted output file.

        Raises:
            FileNotFoundError: If input file doesn't exist
            ValueError: If input file is not a valid ADG file
        """
        self._modifications = []
        input_file = Path(input_path)

        if not input_file.exists():
            raise FileNotFoundError(f"File not found: {input_path}")

        if input_file.suffix.lower() != '.adg':
            raise ValueError(f"Expected .adg file, got: {input_file.suffix}")

        if output_path is None:
            output_path = input_file.parent / f"{input_file.stem}_live11.adg"
        else:
            output_path = Path(output_path)

        # Read and decompress
        xml = self._read_adg(input_file)

        # Apply conversions
        xml = self._convert_header(xml)
        xml = self._remove_envelope_follower(xml)

        # Write compressed output
        self._write_adg(output_path, xml)

        return output_path

    def _read_adg(self, path: Path) -> str:
        """Read and decompress an ADG file."""
        try:
            with gzip.open(path, 'rb') as f:
                return f.read().decode('utf-8')
        except gzip.BadGzipFile:
            raise ValueError(f"Invalid ADG file (not gzip compressed): {path}")

    def _write_adg(self, path: Path, xml: str) -> None:
        """Write and compress an ADG file."""
        with gzip.open(path, 'wb') as f:
            f.write(xml.encode('utf-8'))

    def _convert_header(self, xml: str) -> str:
        """Convert Live 12 header to Live 11 format."""
        new_xml, count = self.LIVE_12_HEADER_PATTERN.subn(self.LIVE_11_HEADER, xml)
        if count > 0:
            self._modifications.append(f"Updated {count} Live 12 header(s) to Live 11")
        return new_xml

    def _remove_envelope_follower(self, xml: str) -> str:
        """Remove Envelope Follower device blocks."""
        new_xml, count = self.ENVELOPE_FOLLOWER_PATTERN.subn('', xml)
        if count > 0:
            self._modifications.append(f"Removed {count} Envelope Follower device(s)")
        return new_xml


def convert_adg(
    input_path: Union[str, Path],
    output_path: Optional[Union[str, Path]] = None
) -> str:
    """
    Convert a Live 12 ADG file to Live 11 format.

    This is a convenience function that wraps ADGConverter.convert().

    Args:
        input_path: Path to the input .adg file
        output_path: Optional path for output file. If not provided,
                    creates input_live11.adg in the same directory.

    Returns:
        String path to the converted output file.

    Raises:
        FileNotFoundError: If input file doesn't exist
        ValueError: If input file is not a valid ADG file
    """
    converter = ADGConverter()
    result = converter.convert(input_path, output_path)
    return str(result)
