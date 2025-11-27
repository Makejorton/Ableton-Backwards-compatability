#!/usr/bin/env python3
"""
Command-line interface for ADG converter.
"""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .converter import ADGConverter


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog='adg-convert',
        description='Convert Ableton Live 12 .adg files to Live 11 format.',
        epilog='Example: adg-convert input.adg -o output.adg'
    )

    parser.add_argument(
        'input',
        type=str,
        nargs='+',
        help='Input .adg file(s) to convert'
    )

    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='Output file path (only valid with single input file). '
             'Default: input_live11.adg'
    )

    parser.add_argument(
        '-d', '--output-dir',
        type=str,
        default=None,
        help='Output directory for converted files (for batch conversion)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Show detailed conversion information'
    )

    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {__version__}'
    )

    return parser


def convert_file(
    converter: ADGConverter,
    input_path: str,
    output_path: Optional[str] = None,
    output_dir: Optional[str] = None,
    verbose: bool = False
) -> bool:
    """
    Convert a single file.

    Returns True if successful, False otherwise.
    """
    try:
        input_file = Path(input_path)

        # Determine output path
        if output_path:
            final_output = output_path
        elif output_dir:
            final_output = Path(output_dir) / f"{input_file.stem}_live11.adg"
        else:
            final_output = None

        result = converter.convert(input_path, final_output)
        print(f"✓ Converted: {input_path} → {result}")

        if verbose and converter.modifications:
            for mod in converter.modifications:
                print(f"  - {mod}")

        return True

    except FileNotFoundError as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return False

    except ValueError as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        return False

    except Exception as e:
        print(f"✗ Unexpected error converting {input_path}: {e}", file=sys.stderr)
        return False


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for CLI."""
    parser = create_parser()
    parsed = parser.parse_args(args)

    # Validate arguments
    if len(parsed.input) > 1 and parsed.output:
        parser.error("--output cannot be used with multiple input files. Use --output-dir instead.")

    # Create output directory if specified
    if parsed.output_dir:
        output_dir = Path(parsed.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

    # Convert files
    converter = ADGConverter()
    success_count = 0
    fail_count = 0

    for input_path in parsed.input:
        if convert_file(
            converter,
            input_path,
            parsed.output,
            parsed.output_dir,
            parsed.verbose
        ):
            success_count += 1
        else:
            fail_count += 1

    # Summary for batch operations
    if len(parsed.input) > 1:
        print(f"\nSummary: {success_count} converted, {fail_count} failed")

    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
