#!/usr/bin/env python3
"""Command line entry point for LeadLine (title generation).

Usage:
    python main.py "Your paragraph goes here."
    echo "Your paragraph." | python main.py
    python main.py --file notes.txt --style concise --style lead
"""

import argparse
import sys

from title_engine import ALL_STYLES, generate_titles


def read_paragraph(args):
    if args.file:
        with open(args.file, encoding="utf-8") as handle:
            return handle.read().strip()
    if args.paragraph:
        return " ".join(args.paragraph).strip()
    if not sys.stdin.isatty():
        return sys.stdin.read().strip()
    return ""


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate extractive titles for a paragraph."
    )
    parser.add_argument("paragraph", nargs="*", help="The paragraph, as words.")
    parser.add_argument("--file", help="Read the paragraph from a text file.")
    parser.add_argument(
        "--style",
        action="append",
        choices=ALL_STYLES,
        dest="styles",
        help="Limit output to a style (repeatable). Default: all styles.",
    )
    args = parser.parse_args(argv)

    paragraph = read_paragraph(args)
    if not paragraph:
        parser.error("Provide a paragraph as an argument, with --file, or on stdin.")

    try:
        titles = generate_titles(paragraph, styles=args.styles)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    for item in titles:
        print(f"{item['style']:<12} {item['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
