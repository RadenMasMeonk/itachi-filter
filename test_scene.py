import unittest
import numpy as np
from main import Scene
from effects import Formation, CROW_COUNT


class SceneTest(unittest.TestCase):
    def test_loop(self):
        s = Scene()
        dark = np.full((90, 160, 3), 40, np.uint8)
        light = np.full_like(dark, 200)
        s.key(ord("b"), 0)
        s.draw(light, 4)
        s.draw(dark, 5)
        s.key(13, 6)
        self.assertIsNone(s.background)
        for i in range(1, 300):
            s.draw(dark if i < 120 else light, 5 + i/60)
        self.assertLessEqual(len(s.loop.frames), 150)
        np.testing.assert_array_equal(s.draw(light, 10)[0], dark)
        np.testing.assert_array_equal(s.draw(dark, 13)[0], light)
        s.key(13, 13)
        s.key(32, 13.1)
        np.testing.assert_array_equal(s.draw(light, 15.2)[0], dark)
        np.testing.assert_array_equal(s.draw(dark, 18)[0], light)
        np.testing.assert_array_equal(s.draw(light, 20.2)[0], dark)
        s.key(ord("b"), 21)
        self.assertIsNone(s.loop)

    def test_formation(self):
        room = np.full((240, 320, 3), 200, np.uint8)
        person = room.copy()
        person[40:, 100:220] = 80
        effect = Formation(person, room)
        self.assertEqual(len(effect.birds), CROW_COUNT)
        np.testing.assert_array_equal(effect.render(room, 0, person), room)
        for start, land, sx, sy, x, y, *_ in effect.birds:
            self.assertTrue(sx < 0 or sx > 320 or sy < 0)
            self.assertLessEqual(effect.arrival[y, x], land + .015)
        partial = effect.render(room, .65, person)
        self.assertTrue(np.any(partial[:, :, 0] == 80))
        np.testing.assert_array_equal(effect.render(room, .95, person), person)
        np.testing.assert_array_equal(effect.render(room, 1, room), room)

    def test_cycle(self):
        s = Scene()
        room = np.zeros((540, 960, 3), np.uint8)
        live = np.full_like(room, 180)
        s.key(98, -5)
        s.draw(live, -1)
        s.draw(room, 0)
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
        s.key(ord("b"), -5)
        s.draw(room, 0)
        s.draw(room, 5)
        s.key(13, 6)
        s.key(32, 7)
        s.draw(room, 8)
        np.testing.assert_array_equal(s.draw(room, 9)[0], room)
