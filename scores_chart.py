"""Task 2: fetch student test scores, compute the average, and draw a bar chart.

Assumption: there is no single canonical public API for student scores, so the script
takes any URL returning either {"students": [{"name": ..., "score": ...}, ...]} or a
bare list of the same objects. A bundled fixture is used by the tests and by --demo.
The chart is written as SVG so the script has no third party dependencies.
"""
from __future__ import annotations

import argparse
import json
import urllib.request
from typing import Any

BAR_WIDTH = 40
GAP = 20
CHART_HEIGHT = 300
PADDING = 40


def fetch_scores(url: str, timeout: int = 30) -> list[dict[str, Any]]:
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310 - caller supplied URL
        payload = json.loads(response.read().decode("utf-8"))
    if isinstance(payload, dict):
        payload = payload.get("students", [])
    return [{"name": str(item["name"]), "score": float(item["score"])} for item in payload]


def average_score(students: list[dict[str, Any]]) -> float:
    if not students:
        raise ValueError("no students to average")
    return sum(s["score"] for s in students) / len(students)


def bar_chart_svg(students: list[dict[str, Any]], width: int = 600) -> str:
    if not students:
        raise ValueError("no students to chart")
    max_score = max(s["score"] for s in students) or 1
    height = CHART_HEIGHT
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height + PADDING}" '
        f'font-family="sans-serif" font-size="12">',
        f'<line x1="{PADDING}" y1="{height}" x2="{width - PADDING}" y2="{height}" stroke="#333"/>',
        f'<line x1="{PADDING}" y1="{PADDING}" x2="{PADDING}" y2="{height}" stroke="#333"/>',
    ]
    for index, student in enumerate(students):
        bar_height = (student["score"] / max_score) * (height - 2 * PADDING)
        x = PADDING + GAP + index * (BAR_WIDTH + GAP)
        y = height - bar_height
        parts.append(f'<rect x="{x}" y="{y:.1f}" width="{BAR_WIDTH}" height="{bar_height:.1f}" fill="#3b6ea5"/>')
        parts.append(f'<text x="{x + BAR_WIDTH / 2:.1f}" y="{y - 6:.1f}" text-anchor="middle">{student["score"]:g}</text>')
        parts.append(
            f'<text x="{x + BAR_WIDTH / 2:.1f}" y="{height + 16}" text-anchor="middle">{student["name"]}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch scores, average them, draw a bar chart.")
    parser.add_argument("--url", default="http://127.0.0.1:8000/scores.json")
    parser.add_argument("--out", default="scores.svg")
    args = parser.parse_args()
    students = fetch_scores(args.url)
    print(f"Average score: {average_score(students):.2f}")
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(bar_chart_svg(students))
    print(f"Chart written to {args.out}")


if __name__ == "__main__":
    main()
