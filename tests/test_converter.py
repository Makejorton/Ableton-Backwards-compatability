"""Tests for the ADG converter."""

import gzip
import tempfile
from pathlib import Path

import pytest

from ableton_converter import ADGConverter, convert_adg


# Sample Live 12 XML content for testing
SAMPLE_LIVE_12_XML = '''<?xml version="1.0" encoding="UTF-8"?>
<Ableton MajorVersion="5" MinorVersion="12.0_12049" SchemaChangeCount="3" Creator="Ableton Live 12.0.1" Revision="abc123">
<GroupDevicePreset>
    <SomeContent>Test content here</SomeContent>
</GroupDevicePreset>
</Ableton>'''

SAMPLE_WITH_ENVELOPE_FOLLOWER = '''<?xml version="1.0" encoding="UTF-8"?>
<Ableton MajorVersion="5" MinorVersion="12.0_12049" SchemaChangeCount="3" Creator="Ableton Live 12.0.1" Revision="abc123">
<GroupDevicePreset>
    <AbletonDevicePreset Id="0">
        <OverwriteProtectionNumber Value="1"/>
        <Device>
            <MxDeviceAudioEffect Id="1">Envelope Follower device content</MxDeviceAudioEffect>
        </Device>
    </AbletonDevicePreset>
    <SomeOtherContent>Keep this</SomeOtherContent>
</GroupDevicePreset>
</Ableton>'''

SAMPLE_LIVE_11_XML = '''<?xml version="1.0" encoding="UTF-8"?>
<Ableton MajorVersion="5" MinorVersion="11.0_11300" SchemaChangeCount="3" Creator="Ableton Live 11.3.21" Revision="5ac24cad7c51ea0671d49e6b4885371f15b57c1e">
<GroupDevicePreset>
    <SomeContent>Already Live 11</SomeContent>
</GroupDevicePreset>
</Ableton>'''


def create_test_adg(content: str, path: Path) -> None:
    """Create a test ADG file with the given XML content."""
    with gzip.open(path, 'wb') as f:
        f.write(content.encode('utf-8'))


def read_adg_content(path: Path) -> str:
    """Read and decompress an ADG file."""
    with gzip.open(path, 'rb') as f:
        return f.read().decode('utf-8')


class TestADGConverter:
    """Tests for the ADGConverter class."""

    def test_convert_live12_to_live11(self, tmp_path):
        """Test converting a Live 12 file to Live 11."""
        input_file = tmp_path / "test.adg"
        create_test_adg(SAMPLE_LIVE_12_XML, input_file)

        converter = ADGConverter()
        output_file = converter.convert(input_file)

        assert output_file.exists()
        assert output_file.name == "test_live11.adg"

        content = read_adg_content(output_file)
        assert 'MinorVersion="11.0_11300"' in content
        assert 'Creator="Ableton Live 11.3.21"' in content

    def test_custom_output_path(self, tmp_path):
        """Test conversion with custom output path."""
        input_file = tmp_path / "input.adg"
        output_file = tmp_path / "custom_output.adg"
        create_test_adg(SAMPLE_LIVE_12_XML, input_file)

        converter = ADGConverter()
        result = converter.convert(input_file, output_file)

        assert result == output_file
        assert output_file.exists()

    def test_remove_envelope_follower(self, tmp_path):
        """Test that Envelope Follower devices are removed."""
        input_file = tmp_path / "test.adg"
        create_test_adg(SAMPLE_WITH_ENVELOPE_FOLLOWER, input_file)

        converter = ADGConverter()
        output_file = converter.convert(input_file)

        content = read_adg_content(output_file)
        assert "Envelope Follower" not in content
        assert "Keep this" in content

    def test_modifications_tracked(self, tmp_path):
        """Test that modifications are tracked."""
        input_file = tmp_path / "test.adg"
        create_test_adg(SAMPLE_LIVE_12_XML, input_file)

        converter = ADGConverter()
        converter.convert(input_file)

        assert len(converter.modifications) > 0
        assert any("header" in mod.lower() for mod in converter.modifications)

    def test_file_not_found(self, tmp_path):
        """Test error handling for missing files."""
        converter = ADGConverter()

        with pytest.raises(FileNotFoundError):
            converter.convert(tmp_path / "nonexistent.adg")

    def test_invalid_extension(self, tmp_path):
        """Test error handling for non-ADG files."""
        input_file = tmp_path / "test.txt"
        input_file.write_text("not an adg file")

        converter = ADGConverter()

        with pytest.raises(ValueError, match=r"Expected .adg file"):
            converter.convert(input_file)

    def test_invalid_gzip(self, tmp_path):
        """Test error handling for invalid gzip files."""
        input_file = tmp_path / "test.adg"
        input_file.write_bytes(b"not gzip compressed")

        converter = ADGConverter()

        with pytest.raises(ValueError, match=r"not gzip compressed"):
            converter.convert(input_file)

    def test_live11_file_unchanged(self, tmp_path):
        """Test that Live 11 files are still processed without errors."""
        input_file = tmp_path / "test.adg"
        create_test_adg(SAMPLE_LIVE_11_XML, input_file)

        converter = ADGConverter()
        output_file = converter.convert(input_file)

        assert output_file.exists()
        content = read_adg_content(output_file)
        assert "Already Live 11" in content


class TestConvertAdgFunction:
    """Tests for the convert_adg convenience function."""

    def test_basic_conversion(self, tmp_path):
        """Test the convenience function."""
        input_file = tmp_path / "test.adg"
        create_test_adg(SAMPLE_LIVE_12_XML, input_file)

        result = convert_adg(str(input_file))

        assert isinstance(result, str)
        assert Path(result).exists()

    def test_with_output_path(self, tmp_path):
        """Test convenience function with output path."""
        input_file = tmp_path / "input.adg"
        output_file = tmp_path / "output.adg"
        create_test_adg(SAMPLE_LIVE_12_XML, input_file)

        result = convert_adg(str(input_file), str(output_file))

        assert result == str(output_file)
        assert output_file.exists()


class TestCLI:
    """Tests for the CLI interface."""

    def test_cli_help(self):
        """Test CLI help output."""
        from ableton_converter.cli import main

        with pytest.raises(SystemExit) as exc_info:
            main(["--help"])

        assert exc_info.value.code == 0

    def test_cli_version(self):
        """Test CLI version output."""
        from ableton_converter.cli import main

        with pytest.raises(SystemExit) as exc_info:
            main(["--version"])

        assert exc_info.value.code == 0

    def test_cli_single_file(self, tmp_path):
        """Test CLI with single file."""
        from ableton_converter.cli import main

        input_file = tmp_path / "test.adg"
        create_test_adg(SAMPLE_LIVE_12_XML, input_file)

        result = main([str(input_file)])

        assert result == 0
        assert (tmp_path / "test_live11.adg").exists()

    def test_cli_missing_file(self, tmp_path):
        """Test CLI with missing file."""
        from ableton_converter.cli import main

        result = main([str(tmp_path / "nonexistent.adg")])

        assert result == 1

    def test_cli_output_dir(self, tmp_path):
        """Test CLI with output directory."""
        from ableton_converter.cli import main

        input_file = tmp_path / "test.adg"
        output_dir = tmp_path / "output"
        create_test_adg(SAMPLE_LIVE_12_XML, input_file)

        result = main([str(input_file), "-d", str(output_dir)])

        assert result == 0
        assert (output_dir / "test_live11.adg").exists()
