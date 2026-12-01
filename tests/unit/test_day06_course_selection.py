import unittest
from portal.app.services.course_selection import module1_course_by_day


class Day06SelectionTests(unittest.TestCase):
    def test_preferred_inline_wins_even_if_supplement_is_last(self):
        courses = [
            {'day': 6, 'release_id': 'day06-matplotlib'},
            {'day': 6, 'release_id': 'day06-matplotlib-v2-inline'},
            {'day': 6, 'release_id': 'module1-official-visualization-v2'},
        ]
        self.assertEqual(module1_course_by_day(courses)[6]['release_id'], 'day06-matplotlib-v2-inline')

    def test_no_preferred_preserves_existing_fallback(self):
        courses = [{'day': 6, 'release_id': 'day06-matplotlib'}]
        self.assertEqual(module1_course_by_day(courses)[6]['release_id'], 'day06-matplotlib')

    def test_other_days_are_unchanged(self):
        courses = [{'day': 5, 'release_id': 'first'}, {'day': 5, 'release_id': 'second'}]
        self.assertEqual(module1_course_by_day(courses)[5]['release_id'], 'second')

if __name__ == '__main__':
    unittest.main()
