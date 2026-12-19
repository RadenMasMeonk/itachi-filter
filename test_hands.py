import unittest

import numpy as np
from hand_tracker import Hold, Tracker, is_seal


class HandTests(unittest.TestCase):
    def test_return_without_keyboard(self):
        from unittest.mock import Mock
        from main import handle_sign, Scene
        scene, hold, tracker = Scene(), Hold(), Mock()
        frame = np.zeros((90, 160, 3), np.uint8)
        scene.background = frame.copy()
        for t, match, hidden in [(0, True, False), (.47, True, False),
                                 (.48, True, True), (.6, False, True),
                                 (.9, False, True), (2.5, True, True),
                                 (2.6, True, True), (2.68, False, True),
                                 (2.72, True, True), (3.09, True, False)]:
            tracker.detect.return_value = (match, int(match))
            handle_sign(scene, hold, tracker, frame, t)
            scene.draw(frame, t)
            self.assertEqual(scene.hidden, hidden, t)

    def test_poses(self):
        hand = [(100, 100)] * 21
        hand[0] = (100, 200)
        hand[8] = (100, 10)
        self.assertFalse(is_seal([hand]))
        self.assertTrue(is_seal([hand, [(x+30, y) for x, y in hand]]))
        hand[12] = (125, 10)
        self.assertTrue(is_seal([hand]))
        hand[16] = (160, 15)
        self.assertFalse(is_seal([hand]))

    def test_hold(self):
        hold = Hold()
        for t, match, trigger in [(0, True, False), (.4, False, False),
                                  (.5, True, False), (1.2, True, True),
                                  (4, True, False), (5, False, False),
                                  (5.5, False, False), (6, True, False),
                                  (6.7, True, True)]:
            self.assertEqual(hold.update(match, t), trigger)

    def test_model(self):
        tracker = Tracker()
        self.addCleanup(tracker.close)
        blank = np.zeros((540, 960, 3), np.uint8)
        self.assertEqual(tracker.detect(blank, 1), (False, 0))
