import copy
import unittest

from agent_animation_brief import EXAMPLE_BRIEF, render_brief, validate_brief


class TestAgentAnimationBrief(unittest.TestCase):
    def test_example_is_valid(self):
        self.assertEqual(validate_brief(EXAMPLE_BRIEF), [])

    def test_render_contains_key_info(self):
        md = render_brief(EXAMPLE_BRIEF)
        self.assertIn("# Animation Brief: Dragon Egg Heist", md)
        self.assertIn("24 fps", md)
        self.assertIn("Nova", md)
        self.assertIn("| 1 | 3s | 72 | slow dolly in |", md)

    def test_missing_fields_reported(self):
        errors = validate_brief({"title": "X"})
        joined = " ".join(errors)
        for field in ("style", "fps", "duration_seconds", "characters", "shots"):
            self.assertIn(field, joined)

    def test_shot_duration_mismatch(self):
        brief = copy.deepcopy(EXAMPLE_BRIEF)
        brief["duration_seconds"] = 20
        errors = validate_brief(brief)
        self.assertTrue(any("sum to 6s" in e for e in errors))

    def test_duplicate_shot_ids_and_render_raises(self):
        brief = copy.deepcopy(EXAMPLE_BRIEF)
        brief["shots"][1]["id"] = 1
        self.assertTrue(any("duplicate shot id" in e for e in validate_brief(brief)))
        with self.assertRaises(ValueError):
            render_brief(brief)


if __name__ == "__main__":
    unittest.main()
