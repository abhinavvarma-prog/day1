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


def scan_folder(folder_path, recursive=True):
    """Scan files in a folder and return summary statistics."""
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a valid directory.", file=sys.stderr)
        sys.exit(1)

    total_files = 0
    total_size = 0
    largest_file = None
    largest_size = 0
    extension_counts = Counter()
    extension_sizes = Counter()

    for root, _dirs, files in os.walk(folder_path):
        for filename in files:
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

            ext = os.path.splitext(filename)[1].lower()
            if not ext:
                ext = "(no extension)"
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


def build_report(folder_path, data, recursive=True):
    """Build a formatted text report from scan data."""
    lines = []
    lines.append("=" * 60)
    lines.append("FOLDER SCAN REPORT")
    lines.append("=" * 60)
    lines.append(f"Folder:    {os.path.abspath(folder_path)}")
    lines.append(f"Scanned:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"Recursive: {'Yes' if recursive else 'No'}")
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
        "--no-recursive",
        action="store_true",
        help="Only scan the top-level folder (do not recurse into subfolders)",
    )
    args = parser.parse_args()

    data = scan_folder(args.folder, recursive=not args.no_recursive)
    report = build_report(args.folder, data, recursive=not args.no_recursive)

    print(report)

    with open(args.output, "w") as f:
        f.write(report + "\n")

    print(f"\nReport saved to: {args.output}")


if __name__ == "__main__":
    main()
