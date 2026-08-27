import tempfile
import unittest
from pathlib import Path

from powerlab.curriculum import LABS, lab_unlocked, level_unlocked, total_stars
from powerlab.progress import ProgressStore, default_progress


class CurriculumTests(unittest.TestCase):
    def test_initial_unlocks(self):
        progress = default_progress()
        self.assertTrue(lab_unlocked(progress, "blocks"))
        self.assertFalse(lab_unlocked(progress, "robot"))
        self.assertTrue(level_unlocked(progress, "blocks", 1))
        self.assertFalse(level_unlocked(progress, "blocks", 2))

    def test_cross_lab_gates(self):
        progress = default_progress()
        progress["completed"]["blocks"] = list(range(1, 7))
        self.assertTrue(lab_unlocked(progress, "robot"))
        progress["completed"]["blocks"] = list(range(1, 13))
        progress["completed"]["robot"] = list(range(1, 7))
        self.assertTrue(lab_unlocked(progress, "galaxy"))
        self.assertEqual(total_stars(progress), 18)
        progress["completed"]["blocks"] = list(range(1, 25))
        progress["completed"]["robot"] = list(range(1, 19))
        progress["completed"]["galaxy"] = list(range(1, 22))
        self.assertTrue(lab_unlocked(progress, "evolution"))

    def test_four_chapters_and_single_concept_arcs(self):
        for lab in LABS.values():
            self.assertEqual(len(lab["lessons"]), 24)
            self.assertEqual(len({lesson.concept for lesson in lab["lessons"]}), 8)
            for start in range(0, 24, 3):
                arc = lab["lessons"][start:start + 3]
                self.assertEqual([lesson.stage for lesson in arc],
                                 ["INTRODUCE", "GUIDED PRACTICE", "INDEPENDENT CHALLENGE"])
                self.assertEqual(len({lesson.concept for lesson in arc}), 1)

    def test_chapter_gate_prevents_racing_ahead(self):
        progress = default_progress()
        progress["completed"]["blocks"] = list(range(1, 7))
        progress["completed"]["robot"] = list(range(1, 7))
        self.assertTrue(level_unlocked(progress, "robot", 7) is False)
        progress["completed"]["blocks"] = list(range(1, 13))
        self.assertTrue(level_unlocked(progress, "robot", 7))

    def test_progress_persists_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            store = ProgressStore(path)
            self.assertTrue(store.complete("blocks", 1))
            self.assertFalse(store.complete("blocks", 1))
            reloaded = ProgressStore(path)
            self.assertEqual(reloaded.data["completed"]["blocks"], [1])


if __name__ == "__main__":
    unittest.main()
