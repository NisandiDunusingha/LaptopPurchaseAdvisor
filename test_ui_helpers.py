"""Run on Windows after installing requirements: python -m unittest test_ui_helpers -v"""
import unittest
from app import validate_preferences, format_specifications


class GuiHelperTests(unittest.TestCase):
    def test_valid_preferences(self):
        self.assertTrue(validate_preferences(dict(usage="Gaming", budget="300000", portability="No")))

    def test_unselected_preference(self):
        self.assertFalse(validate_preferences(dict(usage="Select usage", budget="300000", portability="No")))

    def test_missing_preference(self):
        self.assertFalse(validate_preferences(dict(usage="Gaming", budget="300000")))

    def test_unknown_preference(self):
        self.assertFalse(validate_preferences(dict(usage="Unknown", budget="300000", portability="No")))

    def test_result_formatting(self):
        self.assertEqual(format_specifications(dict(CPU="Example", RAM=16, SSD="Example", GPU="Example")),
                         dict(CPU="Example", RAM="16", SSD="Example", GPU="Example"))

    def test_missing_or_empty_results(self):
        self.assertEqual(format_specifications(dict(CPU=None, RAM="", SSD="  ")),
                         dict(CPU="—", RAM="—", SSD="—", GPU="—"))

    def test_invalid_result(self):
        with self.assertRaises(TypeError):
            format_specifications("not a mapping")


if __name__ == "__main__":
    unittest.main()
