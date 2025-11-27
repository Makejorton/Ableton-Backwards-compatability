# Ableton Backwards Compatibility Converter

Convert Ableton Live 12 `.adg` files to Live 11 format.

## Features

- Converts Live 12 ADG files to Live 11 compatible format
- Updates version headers automatically
- Removes Live 12-only devices (Envelope Follower)
- Batch conversion support
- No external dependencies (uses Python standard library only)

## Installation

### From source

```bash
git clone https://github.com/Makejorton/Ableton-Backwards-compatability.git
cd Ableton-Backwards-compatability
pip install -e .
```

### Using pip (when published)

```bash
pip install ableton-converter
```

## Usage

### Command Line

Convert a single file:
```bash
adg-convert input.adg
# Creates: input_live11.adg
```

Convert with custom output path:
```bash
adg-convert input.adg -o output.adg
```

Batch convert multiple files:
```bash
adg-convert *.adg -d converted/
```

Show detailed conversion info:
```bash
adg-convert input.adg -v
```

### Python API

```python
from ableton_converter import convert_adg, ADGConverter

# Simple conversion
output_path = convert_adg("input.adg")
print(f"Converted to: {output_path}")

# With custom output path
output_path = convert_adg("input.adg", "output.adg")

# Using the class for more control
converter = ADGConverter()
result = converter.convert("input.adg")

# Check what modifications were made
for mod in converter.modifications:
    print(mod)
```

## How It Works

The converter performs the following transformations:

1. **Header Update**: Replaces Live 12 version headers with Live 11 compatible headers
2. **Device Removal**: Removes Live 12-only devices (like Envelope Follower) that aren't supported in Live 11

### Supported Conversions

| Source Version | Target Version |
|---------------|----------------|
| Live 12.x     | Live 11.3.21   |

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/Makejorton/Ableton-Backwards-compatability.git
cd Ableton-Backwards-compatability

# Install in development mode
pip install -e .

# Install development dependencies
pip install -r requirements.txt
```

### Running Tests

```bash
pytest
```

### Code Style

This project uses [Ruff](https://github.com/astral-sh/ruff) for linting:

```bash
ruff check .
```

## Requirements

- Python 3.8 or higher
- No external dependencies

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Disclaimer

This tool is not affiliated with or endorsed by Ableton AG. Use at your own risk. Always keep backups of your original files.
