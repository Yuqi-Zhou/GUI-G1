"""Grounding rewards for continuous xyxy coordinates in the supplied image."""
import ast
import math
import os
from datetime import datetime


def _valid(box, width, height):
    return (
        isinstance(box, (list, tuple))
        and len(box) == 4
        and all(type(v) in (int, float) for v in box)
        and 0 <= box[0] < box[2] <= width
        and 0 <= box[1] < box[3] <= height
    )


def _prediction(content):
    if not isinstance(content, str):
        return None
    lines = content.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == "```json":
            content = "\n".join(lines[i + 1:]).partition("```")[0]
            break
    try:
        data = ast.literal_eval(content.strip())
    except (ValueError, SyntaxError, RecursionError):
        return None
    if isinstance(data, list) and data and isinstance(data[0], dict):
        return data[0].get("bbox_2d")
    return None


def _iou(p, g, width, height):
    dx = max(0, min(p[2], g[2]) - max(p[0], g[0]))
    dy = max(0, min(p[3], g[3]) - max(p[1], g[1]))
    inter = dx * dy
    union = (p[2] - p[0]) * (p[3] - p[1]) + (g[2] - g[0]) * (g[3] - g[1]) - inter
    return 0.25 * min(1.0, inter / union) if union > 0 else 0.0


def _hit(p, g, width, height):
    x, y = (p[0] + p[2]) / 2, (p[1] + p[3]) / 2
    return float(g[0] <= x <= g[2] and g[1] <= y <= g[3])


def _box(p, g, width, height):
    similarities = [1 - abs(a - b) / size for a, b, size in zip(p, g, (width, height) * 2)]
    if min(similarities) <= 0:
        return 0.0
    return 0.125 * 4 / sum(1 / s for s in similarities)


def _score(metric, completions, solution, images):
    if not len(completions) == len(solution) == len(images):
        raise ValueError("Expected one solution and image per completion")
    rewards = []
    for completion, gold, image in zip(completions, solution, images):
        width, height = image.width, image.height
        if not (math.isfinite(width) and math.isfinite(height) and _valid(gold, width, height)):
            raise ValueError("Invalid target box or image dimensions")
        content = completion[0].get("content") if completion and isinstance(completion[0], dict) else None
        pred = _prediction(content)
        reward = metric(pred, gold, width, height) if _valid(pred, width, height) else 0.0
        rewards.append(reward)
        if os.getenv("DEBUG_MODE") == "true":
            name = metric.__name__[1:]
            path = os.path.splitext(os.environ["LOG_PATH"])[0]
            with open(f"{path}_{name}.txt", "a", encoding="utf-8") as log:
                log.write(f"{datetime.now()} {name} reward: {reward}\nContent: {content}\nSolution: {gold}\n")
    return rewards


def iou_reward(completions, solution, image, **kwargs):
    return _score(_iou, completions, solution, image)


def hit_reward(completions, solution, image, **kwargs):
    return _score(_hit, completions, solution, image)


def box_reward(completions, solution, image, **kwargs):
    return _score(_box, completions, solution, image)
