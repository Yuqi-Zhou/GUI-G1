import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from open_r1.grounding_rewards import box_reward, hit_reward, iou_reward


def output(box):
    return [{"content": json.dumps([{"bbox_2d": box}])}]


@patch.dict(os.environ, {"DEBUG_MODE": "false"})
class RewardTest(unittest.TestCase):
    image = SimpleNamespace(width=100, height=80)
    gold = [0, 0, 10, 10]

    def scores(self, completion, gold=None):
        return [fn([completion], [gold or self.gold], image=[self.image])[0]
                for fn in (hit_reward, iou_reward, box_reward)]

    def test_perfect(self):
        for box in (self.gold, [0, 0, 100, 80], [99, 0, 100, 10], [0, 0, 0.5, 0.25]):
            self.assertEqual(self.scores(output(box), box), [1, 0.25, 0.125])

    def test_invalid_predictions(self):
        for box in ([0, 0, 144, 10], [0, 0, 10, 81], [-1, 0, 10, 10],
                    [0, 0, 0, 1], [9, 0, 1, 1], [0, 0, 1], [False, 0, 1, 1]):
            with self.subTest(box=box):
                self.assertEqual(self.scores(output(box)), [0, 0, 0])
        for text in ("bad", "[]", "[{}]", "[{'bbox_2d':[0,0,1e999,10]}]"):
            self.assertEqual(self.scores([{"content": text}]), [0, 0, 0])

    def test_overlap(self):
        self.assertAlmostEqual(self.scores(output([9, 0, 19, 10]))[1], 0.25 / 19)
        self.assertEqual(self.scores(output([10, 0, 20, 10]))[1], 0)
        self.assertEqual(self.scores(output([0, 0, 20, 20]))[0], 1)

    def test_fenced(self):
        msg = output(self.gold)
        msg[0]["content"] = "Answer:\n```json\n" + msg[0]["content"] + "\n```"
        self.assertEqual(self.scores(msg), [1, 0.25, 0.125])

    def test_alignment(self):
        second = [110, 10, 120, 20]
        images = [self.image, SimpleNamespace(width=120, height=30)]
        boxes = [self.gold, second]
        self.assertEqual(hit_reward(list(map(output, boxes)), boxes, image=images), [1, 1])
        with self.assertRaises(ValueError):
            hit_reward([output(self.gold)], boxes, image=images)
        with self.assertRaises(ValueError):
            self.scores(output(self.gold), second)


if __name__ == "__main__":
    unittest.main()
