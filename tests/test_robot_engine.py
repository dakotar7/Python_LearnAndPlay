import unittest

from powerlab.robot_engine import LEVELS, RobotEngine, expand_step, required_technique, shortest_solution


class RobotEngineTests(unittest.TestCase):
    def test_all_authored_levels_have_a_solution(self):
        for index, level in enumerate(LEVELS, 1):
            with self.subTest(level=index):
                solution = shortest_solution(level)
                self.assertIsNotNone(solution)
                engine = RobotEngine(index)
                for action in solution:
                    self.assertTrue(engine.execute(action))
                self.assertTrue(engine.collected)

    def test_repeat_expands_and_solves_corridor(self):
        engine = RobotEngine(10)
        actions = expand_step(engine, "repeat", 3) + ["collect"]
        for action in actions:
            engine.execute(action)
        self.assertTrue(engine.collected)
        self.assertTrue(required_technique(10, [("repeat", 3), ("collect", 0)]))

    def test_sensor_strategy_solves_sensor_level(self):
        for level in range(16, 19):
            engine = RobotEngine(level)
            for _ in range(16):
                for action in expand_step(engine, "sensor", 0):
                    engine.execute(action)
                if engine.at_crystal():
                    break
            self.assertTrue(engine.at_crystal())
            self.assertTrue(engine.execute("collect"))

    def test_each_advanced_arc_requires_its_command_kind(self):
        self.assertTrue(required_technique(13, [("conditional", 0)]))
        self.assertFalse(required_technique(13, [("collect", 0)]))
        self.assertTrue(required_technique(19, [("while", 0)]))
        self.assertTrue(required_technique(24, [("function", 0)]))


if __name__ == "__main__":
    unittest.main()
