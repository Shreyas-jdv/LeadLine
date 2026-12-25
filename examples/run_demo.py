#!/usr/bin/env python3
"""Run the title engine over every sample paragraph in data/examples.json."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from title_engine import generate_titles

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "examples.json")


def main():
    with open(DATA, encoding="utf-8") as handle:
        examples = json.load(handle)
    print(f"LeadLine demo: {len(examples)} sample paragraphs\n")
    for i, example in enumerate(examples, 1):
        print(f"[{i}] ({example['topic']}) {example['paragraph'][:90]}...")
        print(f"    reference : {example['reference_title']}")
        for item in generate_titles(example["paragraph"]):
            print(f"    {item['style']:<12}: {item['title']}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
