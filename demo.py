#!/usr/bin/env python3
"""Generate two synthetic SKP files and run real GLB preflight on each."""
import argparse
import json
from pathlib import Path
from openskp.create import create
from skp_preflight import run

PLATFORM_END = 144
BEFORE = 150
AFTER = 144
DECK_END = 240

def sample(path, start):
    b = create()
    platform = b.add_material("Platform", (146, 171, 207))
    walkway = b.add_material("Walkway", (100, 178, 153))
    for left, right, color in (
        (0, PLATFORM_END, platform), (start, DECK_END, walkway)
    ):
        b.add_face([(left, 0, 24), (right, 0, 24),
                    (right, 40, 24), (left, 40, 24)], material=color,
                   back_material=color)
    b.save(str(path))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("demo-output"))
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    summary = {}
    for label, offset in (("before", BEFORE), ("after", AFTER)):
        model = args.out / f"{label}.skp"
        sample(model, offset)
        report = run(model, args.out / label)
        summary[label] = {
            "skp_parse": report["checks"]["skp_parse"],
            "geometry_export": report["checks"]["geometry_export"],
            "input_unchanged": report["checks"]["input_unchanged"],
            "design_gap_mm": round((offset - PLATFORM_END) * 25.4, 1),
            "gap_source": "known demo geometry, not automatically detected",
        }
    out = json.dumps(summary, indent=2) + "\n"
    (args.out / "demo-summary.json").write_text(out, encoding="utf-8")
    print(out, end="")

if __name__ == "__main__":
    main()
