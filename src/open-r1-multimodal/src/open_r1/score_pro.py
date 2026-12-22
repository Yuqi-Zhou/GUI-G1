"""Score saved ScreenSpot-Pro predictions, not model generation."""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from open_r1.grounding_rewards import _hit, _valid


def score(directory, predictions):
    targets = {}
    for path in sorted(directory.glob("*.json")):
        for row in json.loads(path.read_text(encoding="utf-8")):
            key = row["id"]
            # inventor_windows_60 starts at y=-1. Keep the official target
            # for hit testing, but require a nonempty visible intersection.
            x1, y1, x2, y2 = row["bbox"]
            w, h = row["img_size"]
            if key in targets or not (max(0, x1) < min(w, x2) and max(0, y1) < min(h, y2)):
                raise ValueError(f"Duplicate ID or invalid target: {key}")
            targets[key] = row
    if len(targets) != 1581:
        raise ValueError(f"Expected 1581 targets, found {len(targets)}")

    boxes = {}
    for line in predictions:
        pred = json.loads(line)
        key = pred["id"]
        if key not in targets or key in boxes:
            raise ValueError(f"Unknown or repeated prediction: {key}")
        boxes[key] = pred.get("bbox_2d")

    counts = defaultdict(lambda: defaultdict(list))
    invalid = 0
    for key, row in targets.items():
        box = boxes.get(key)
        valid = _valid(box, *row["img_size"])
        invalid += int(key in boxes and not valid)
        hit = int(valid and _hit(box, row["bbox"], *row["img_size"]))
        counts["overall"]["all"].append(hit)
        for field in ("group", "ui_type", "application", "platform"):
            counts[field][row[field]].append(hit)

    result = {"missing": len(targets) - len(boxes), "invalid": invalid}
    for field, groups in counts.items():
        result[field] = {
            name: {"hits": sum(values), "total": len(values), "percent": 100 * sum(values) / len(values)}
            for name, values in groups.items()
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("predictions", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    print(json.dumps(score(args.annotations, args.predictions), indent=2, sort_keys=True))
