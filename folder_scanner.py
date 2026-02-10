#!/usr/bin/env python3
"""Command-line tool that scans a folder and generates a summary report."""

import argparse
import os
import sys
from collections import Counter
from datetime import datetime


def format_size(size_bytes):
    """Convert bytes to a human-readable string."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} PB"


def scan_folder(folder_path, filter_extensions=None):
    """Scan all files in a folder and return summary data.

    Args:
        folder_path: Path to the folder to scan.
        filter_extensions: Optional list of extensions to include (e.g. [".txt", ".py"]).
    """
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    # Normalize filter extensions
    if filter_extensions:
        filter_extensions = {
            ext if ext.startswith(".") else f".{ext}"
            for ext in (e.lower() for e in filter_extensions)
        }

    total_files = 0
    total_size = 0
    largest_file = None
    largest_size = 0
    extension_counts = Counter()
    extension_sizes = Counter()

    for root, _dirs, files in os.walk(folder_path):
        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            if not ext:
                ext = "(no extension)"

            if filter_extensions and ext not in filter_extensions:
                continue

            filepath = os.path.join(root, filename)
            try:
                file_size = os.path.getsize(filepath)
            except OSError:
                continue

            total_files += 1
            total_size += file_size

            if file_size > largest_size:
                largest_size = file_size
                largest_file = filepath

            extension_counts[ext] += 1
            extension_sizes[ext] += file_size

    return {
        "total_files": total_files,
        "total_size": total_size,
        "largest_file": largest_file,
        "largest_size": largest_size,
        "extension_counts": extension_counts,
        "extension_sizes": extension_sizes,
    }


def build_report(folder_path, data, filter_extensions=None):
    """Build a formatted text report from scan data."""
    lines = []
    lines.append("=" * 60)
    lines.append("FOLDER SCAN REPORT")
    lines.append("=" * 60)
    lines.append(f"Folder:    {os.path.abspath(folder_path)}")
    lines.append(f"Scanned:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if filter_extensions:
        lines.append(f"Filter:    {', '.join(sorted(filter_extensions))}")
    lines.append("")
    lines.append(f"Total files:   {data['total_files']}")
    lines.append(f"Total size:    {format_size(data['total_size'])}")
    lines.append("")

    if data["largest_file"]:
        lines.append(f"Largest file:  {data['largest_file']}")
        lines.append(f"Largest size:  {format_size(data['largest_size'])}")
    else:
        lines.append("Largest file:  (none — folder is empty)")

    lines.append("")
    lines.append("-" * 60)
    lines.append("FILE TYPES BREAKDOWN")
    lines.append("-" * 60)
    lines.append(f"{'Extension':<20} {'Count':>8} {'Total Size':>15}")
    lines.append(f"{'─' * 20} {'─' * 8} {'─' * 15}")

    for ext, count in data["extension_counts"].most_common():
        size = format_size(data["extension_sizes"][ext])
        lines.append(f"{ext:<20} {count:>8} {size:>15}")

    lines.append("=" * 60)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Scan a folder and generate a summary report."
    )
    parser.add_argument("folder", help="Path to the folder to scan")
    parser.add_argument(
        "-o",
        "--output",
        default="scan_report.txt",
        help="Output report file (default: scan_report.txt)",
    )
    parser.add_argument(
        "-f",
        "--filter",
        nargs="+",
        metavar="EXT",
        help="Only include files with these extensions (e.g. -f .txt .py)",
    )
    args = parser.parse_args()

    data = scan_folder(args.folder, filter_extensions=args.filter)
    report = build_report(args.folder, data, filter_extensions=args.filter)

    print(report)

    with open(args.output, "w") as f:
        f.write(report + "\n")

    print(f"\nReport saved to: {args.output}")


if __name__ == "__main__":
    main()
