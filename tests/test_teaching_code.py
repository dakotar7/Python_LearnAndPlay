import unittest

from powerlab.block_engine import lesson_code
from powerlab.evolution_academy import code_for as evolution_code
from powerlab.space_academy import code_for as space_code


class TeachingCodeTests(unittest.TestCase):
    def test_every_block_mission_has_visible_code(self):
        for level in range(1, 25):
            self.assertTrue(lesson_code(level).strip())

    def test_every_simulation_mission_has_visible_code(self):
        for level in range(1, 25):
            self.assertTrue(space_code(level, 1.0).strip())
            self.assertTrue(evolution_code(level, "speed", .18, 36).strip())


if __name__ == "__main__":
    unittest.main()
