import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scores_chart  # noqa: E402

STUDENTS = [{"name": "Asha", "score": 90}, {"name": "Ravi", "score": 60}, {"name": "Meera", "score": 75}]


class ScoresChartTests(unittest.TestCase):
    def test_average(self):
        self.assertAlmostEqual(scores_chart.average_score(STUDENTS), 75.0)

    def test_average_of_empty_input_raises(self):
        with self.assertRaises(ValueError):
            scores_chart.average_score([])

    def test_chart_contains_one_bar_per_student(self):
        svg = scores_chart.bar_chart_svg(STUDENTS)
        self.assertEqual(svg.count("<rect"), 3)
        for student in STUDENTS:
            self.assertIn(student["name"], svg)

    def test_chart_scales_tallest_bar_to_full_height(self):
        svg = scores_chart.bar_chart_svg(STUDENTS)
        self.assertIn('height="220.0"', svg)

    def test_chart_of_empty_input_raises(self):
        with self.assertRaises(ValueError):
            scores_chart.bar_chart_svg([])


if __name__ == "__main__":
    unittest.main()
