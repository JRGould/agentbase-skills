#!/usr/bin/env python3
"""Render bucketed Loki metric CSV as an SVG chart.

Input CSV columns:
  bucket,series,value

The script intentionally uses only the Python standard library so agents can run
it without installing plotting packages.
"""

from __future__ import annotations

import argparse
import csv
import html
import math
from pathlib import Path


PALETTE = [
    "#2563eb",
    "#dc2626",
    "#16a34a",
    "#ca8a04",
    "#7c3aed",
    "#0891b2",
    "#db2777",
    "#4b5563",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render bucketed Loki metrics as SVG")
    parser.add_argument("input_csv", help="CSV with bucket,series,value columns")
    parser.add_argument("output_svg", help="Path for SVG output")
    parser.add_argument("--kind", choices=["line", "stacked-bar"], default="line")
    parser.add_argument("--title", default="Loki metric trend")
    parser.add_argument("--x-label", default="Bucket")
    parser.add_argument("--y-label", default="Value")
    parser.add_argument("--width", type=int, default=1000)
    parser.add_argument("--height", type=int, default=560)
    parser.add_argument(
        "--annotate",
        action="append",
        default=[],
        metavar="BUCKET=LABEL",
        help="Add a vertical callout at a bucket. Repeat for multiple annotations.",
    )
    return parser.parse_args()


def read_rows(path: Path) -> tuple[list[str], list[str], dict[tuple[str, str], float]]:
    buckets: list[str] = []
    series: list[str] = []
    values: dict[tuple[str, str], float] = {}

    with path.open(newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        required = {"bucket", "series", "value"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"Missing required CSV columns: {', '.join(sorted(missing))}")

        for row in reader:
            bucket = (row.get("bucket") or "").strip()
            name = (row.get("series") or "").strip()
            raw_value = (row.get("value") or "").strip()
            if not bucket or not name or not raw_value:
                continue
            try:
                value = float(raw_value)
            except ValueError as exc:
                raise SystemExit(f"Invalid numeric value {raw_value!r}") from exc
            if bucket not in buckets:
                buckets.append(bucket)
            if name not in series:
                series.append(name)
            values[(bucket, name)] = values.get((bucket, name), 0.0) + value

    if not buckets or not series:
        raise SystemExit("No data rows found")

    return buckets, series, values


def nice_max(value: float) -> float:
    if value <= 0:
        return 1
    magnitude = 10 ** math.floor(math.log10(value))
    normalized = value / magnitude
    if normalized <= 1:
        nice = 1
    elif normalized <= 2:
        nice = 2
    elif normalized <= 5:
        nice = 5
    else:
        nice = 10
    return nice * magnitude


def text(x: float, y: float, content: str, **attrs: str) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{html.escape(str(value))}"' for key, value in attrs.items())
    return f'<text x="{x:.1f}" y="{y:.1f}" {attr_text}>{html.escape(content)}</text>'


def line(x1: float, y1: float, x2: float, y2: float, **attrs: str) -> str:
    attr_text = " ".join(f'{key.replace("_", "-")}="{html.escape(str(value))}"' for key, value in attrs.items())
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" {attr_text}/>'


def parse_annotations(raw_annotations: list[str], buckets: list[str]) -> list[tuple[str, str]]:
    annotations: list[tuple[str, str]] = []
    for raw_annotation in raw_annotations:
        separator = "=" if "=" in raw_annotation else ":"
        if separator not in raw_annotation:
            raise SystemExit(f"Invalid annotation {raw_annotation!r}; use BUCKET=LABEL")
        bucket, label = [part.strip() for part in raw_annotation.split(separator, 1)]
        if bucket not in buckets:
            raise SystemExit(f"Annotation bucket {bucket!r} is not present in CSV buckets")
        if not label:
            raise SystemExit(f"Annotation for bucket {bucket!r} has an empty label")
        annotations.append((bucket, label))
    return annotations


def render_svg(args: argparse.Namespace, buckets: list[str], series: list[str], values: dict[tuple[str, str], float]) -> str:
    width = max(args.width, 640)
    height = max(args.height, 360)
    margin_left = 86
    margin_right = 180
    margin_top = 70
    margin_bottom = 105
    plot_width = width - margin_left - margin_right
    plot_height = height - margin_top - margin_bottom
    plot_x = margin_left
    plot_y = margin_top
    bottom = plot_y + plot_height

    if args.kind == "stacked-bar":
        max_value = max(sum(values.get((bucket, name), 0.0) for name in series) for bucket in buckets)
    else:
        max_value = max(values.values())
    y_max = nice_max(max_value)

    def y_for(value: float) -> float:
        return bottom - (value / y_max) * plot_height

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        text(width / 2, 34, args.title, text_anchor="middle", font_family="Arial, sans-serif", font_size="22", font_weight="700", fill="#111827"),
        text(width / 2, height - 20, args.x_label, text_anchor="middle", font_family="Arial, sans-serif", font_size="13", fill="#374151"),
        f'<g transform="translate(18 {height / 2}) rotate(-90)">',
        text(0, 0, args.y_label, text_anchor="middle", font_family="Arial, sans-serif", font_size="13", fill="#374151"),
        "</g>",
        f'<rect x="{plot_x}" y="{plot_y}" width="{plot_width}" height="{plot_height}" fill="#f9fafb" stroke="#d1d5db"/>',
    ]

    tick_count = 5
    for index in range(tick_count + 1):
        value = y_max * index / tick_count
        y = y_for(value)
        parts.append(line(plot_x, y, plot_x + plot_width, y, stroke="#e5e7eb", stroke_width="1"))
        parts.append(text(plot_x - 10, y + 4, f"{value:g}", text_anchor="end", font_family="Arial, sans-serif", font_size="12", fill="#4b5563"))

    if args.kind == "stacked-bar":
        bucket_width = plot_width / max(len(buckets), 1)
        x_positions = [plot_x + bucket_width * (index + 0.5) for index in range(len(buckets))]
    elif len(buckets) == 1:
        x_positions = [plot_x + plot_width / 2]
    else:
        x_positions = [plot_x + (plot_width * index / (len(buckets) - 1)) for index in range(len(buckets))]

    max_label_count = 12
    label_step = max(1, math.ceil(len(buckets) / max_label_count))
    for index, bucket in enumerate(buckets):
        x = x_positions[index]
        parts.append(line(x, bottom, x, bottom + 5, stroke="#6b7280", stroke_width="1"))
        if index % label_step == 0 or index == len(buckets) - 1:
            parts.append(
                f'<g transform="translate({x:.1f} {bottom + 19:.1f}) rotate(35)">'
                + text(0, 0, bucket, text_anchor="start", font_family="Arial, sans-serif", font_size="11", fill="#374151")
                + "</g>"
            )

    parts.append(line(plot_x, bottom, plot_x + plot_width, bottom, stroke="#374151", stroke_width="1.4"))
    parts.append(line(plot_x, plot_y, plot_x, bottom, stroke="#374151", stroke_width="1.4"))

    if args.kind == "stacked-bar":
        bar_width = min(58, bucket_width * 0.68)
        for bucket_index, bucket in enumerate(buckets):
            x = x_positions[bucket_index] - bar_width / 2
            cumulative = 0.0
            for series_index, name in enumerate(series):
                value = values.get((bucket, name), 0.0)
                if value <= 0:
                    continue
                y_top = y_for(cumulative + value)
                y_bottom = y_for(cumulative)
                color = PALETTE[series_index % len(PALETTE)]
                parts.append(
                    f'<rect x="{x:.1f}" y="{y_top:.1f}" width="{bar_width:.1f}" height="{max(1, y_bottom - y_top):.1f}" fill="{color}">'
                    f"<title>{html.escape(bucket)} {html.escape(name)}: {value:g}</title></rect>"
                )
                cumulative += value
    else:
        for series_index, name in enumerate(series):
            color = PALETTE[series_index % len(PALETTE)]
            points: list[str] = []
            for bucket_index, bucket in enumerate(buckets):
                x = x_positions[bucket_index]
                y = y_for(values.get((bucket, name), 0.0))
                points.append(f"{x:.1f},{y:.1f}")
            parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" points="{" ".join(points)}"/>')
            for bucket_index, bucket in enumerate(buckets):
                x = x_positions[bucket_index]
                value = values.get((bucket, name), 0.0)
                y = y_for(value)
                parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{color}"><title>{html.escape(bucket)} {html.escape(name)}: {value:g}</title></circle>')

    x_by_bucket = dict(zip(buckets, x_positions))
    annotations = parse_annotations(args.annotate, buckets)
    for annotation_index, (bucket, label) in enumerate(annotations):
        x = x_by_bucket[bucket]
        label_width = min(230, max(96, len(label) * 6.5 + 18))
        label_height = 23
        label_x = min(max(x + 9, plot_x + 4), plot_x + plot_width - label_width - 4)
        label_y = plot_y + 10 + (annotation_index % 6) * 28
        parts.append(line(x, plot_y, x, bottom, stroke="#111827", stroke_width="1.2", stroke_dasharray="4 4"))
        parts.append(
            f'<rect x="{label_x:.1f}" y="{label_y:.1f}" width="{label_width:.1f}" height="{label_height}" '
            'rx="4" fill="#111827" opacity="0.9"/>'
        )
        parts.append(
            text(
                label_x + 8,
                label_y + 16,
                label,
                font_family="Arial, sans-serif",
                font_size="11",
                fill="#ffffff",
            )
        )

    legend_x = plot_x + plot_width + 26
    legend_y = plot_y + 8
    parts.append(text(legend_x, legend_y, "Series", font_family="Arial, sans-serif", font_size="13", font_weight="700", fill="#111827"))
    for index, name in enumerate(series):
        y = legend_y + 24 + index * 22
        color = PALETTE[index % len(PALETTE)]
        parts.append(f'<rect x="{legend_x:.1f}" y="{y - 10:.1f}" width="13" height="13" fill="{color}"/>')
        parts.append(text(legend_x + 20, y + 1, name, font_family="Arial, sans-serif", font_size="12", fill="#374151"))

    parts.append("</svg>")
    return "\n".join(parts)


def main() -> None:
    args = parse_args()
    buckets, series, values = read_rows(Path(args.input_csv))
    svg = render_svg(args, buckets, series, values)
    output = Path(args.output_svg)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(svg, encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
