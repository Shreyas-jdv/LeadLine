#!/usr/bin/env python3
"""Evaluate the title engine against the human reference titles.

Metric: content-word overlap. For one example and one generated title,
overlap = (number of distinct content words of the reference title that
also appear in the generated title) / (number of distinct content words
in the reference title). Content words are words of length 3 or more that
are not stopwords, using the engine's own definitions.

Reported per style as the mean overlap across all examples, and as a
"best of styles" figure that takes, per example, the best overlap any
single generated title achieved. Generation time is the wall-clock time
of one full generate_titles call, averaged across examples.
"""

import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from title_engine import generate_titles
from title_engine.generator import _content_words

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "examples.json")


def overlap(reference_title, generated_title):
    reference = set(_content_words(reference_title))
    if not reference:
        return 0.0
    generated = set(_content_words(generated_title))
    return len(reference & generated) / len(reference)


def main():
    with open(DATA, encoding="utf-8") as handle:
        examples = json.load(handle)

    per_style = {}
    best_scores = []
    times_ms = []

    for example in examples:
        start = time.perf_counter()
        titles = generate_titles(example["paragraph"])
        times_ms.append((time.perf_counter() - start) * 1000.0)
        scores = [
            (item["style"], overlap(example["reference_title"], item["title"]))
            for item in titles
        ]
        for style, score in scores:
            per_style.setdefault(style, []).append(score)
        best_scores.append(max(score for _, score in scores))

    print(f"Examples evaluated : {len(examples)}")
    print("Metric             : content-word overlap with the reference title")
    print()
    for style in ("concise", "descriptive", "lead", "question"):
        if style in per_style:
            values = per_style[style]
            mean = sum(values) / len(values)
            print(f"  {style:<12} mean overlap {mean:.3f}  (present for {len(values)}/{len(examples)} examples)")
    print(f"  {'best of styles':<12} mean overlap {sum(best_scores) / len(best_scores):.3f}")
    print()
    print(f"Generation time    : {sum(times_ms) / len(times_ms):.2f} ms per paragraph on average")
    print(f"                     slowest {max(times_ms):.2f} ms, fastest {min(times_ms):.2f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
