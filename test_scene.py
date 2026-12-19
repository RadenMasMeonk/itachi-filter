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
        s.key(32, 6)
        self.assertTrue(s.draw(live, 7)[0].any())
        np.testing.assert_array_equal(s.draw(live, 8)[0], room)
        s.key(32, 9)
        np.testing.assert_array_equal(s.draw(live, 11)[0], live)
        s.key(99, 12)
        self.assertEqual(s.draw(live, 12)[1], "")
        s.key(98, 13)
        self.assertIsNone(s.background)
