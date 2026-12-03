import unittest
from scripts.check_release import validate_tag, version


class ReleaseTests(unittest.TestCase):
    def test_version_tag_matches_source(self):
        validate_tag('v' + version(), version())

    def test_wrong_version_tag_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_tag('v999.0.0', version())


if __name__ == '__main__':
    unittest.main()
