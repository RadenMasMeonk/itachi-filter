import unittest
import numpy as np
from main import Scene


class SceneTest(unittest.TestCase):
    def test_cycle(self):
        s = Scene()
        room = np.zeros((540, 960, 3), np.uint8)
        live = np.full_like(room, 180)
        s.key(98, 0)
        s.draw(live, 4)
        self.assertIsNone(s.background)
        s.draw(room, 5)
        s.key(32, 5)
        np.testing.assert_array_equal(s.draw(live, 5.2)[0], room)
        self.assertIsNone(s.background)
        s.key(13, 5.5)
        s.key(32, 6)
        self.assertFalse(np.array_equal(s.draw(live, 6.5)[0], live))
        for moment in (6.4, 6.9, 7.4, 7.9):
            s.key(32, moment)
        np.testing.assert_array_equal(s.draw(live, 8)[0], room)
        s.key(32, 8.1)
        self.assertTrue(s.hidden)
        s.key(32, 9)
        s.draw(live, 10)
        np.testing.assert_array_equal(s.draw(live, 11)[0], live)
        s.key(99, 12)
        self.assertEqual(s.draw(live, 12)[1], "")
        s.key(98, 13)
        self.assertIsNone(s.background)

    def test_empty_room(self):
        s = Scene()
        room = np.zeros((240, 320, 3), np.uint8)
        s.key(ord("b"), 0)
        s.draw(room, 5)
        s.key(13, 6)
        s.key(32, 7)
        s.draw(room, 8)
        np.testing.assert_array_equal(s.draw(room, 9)[0], room)
