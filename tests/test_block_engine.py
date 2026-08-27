import unittest

from powerlab.block_engine import BlockEngine, level_target


class BlockEngineTests(unittest.TestCase):
    def test_every_level_pattern_completes_its_goal(self):
        for level in range(1, 25):
            with self.subTest(level=level):
                engine = BlockEngine()
                engine.set_level(level)
                engine.run_lesson_pattern()
                self.assertTrue(engine.goal_complete())

    def test_advanced_level_requires_python_technique(self):
        engine = BlockEngine()
        engine.set_level(16)
        for (x, y), block in level_target(16).items():
            engine.place(block, x, y)
        self.assertFalse(engine.goal_complete())

    def test_invalid_coordinate_is_rejected(self):
        engine = BlockEngine()
        with self.assertRaises(ValueError):
            engine.place("stone", 99, 2)


if __name__ == "__main__":
    unittest.main()
