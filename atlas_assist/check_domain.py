import unittest
from copy import deepcopy
from domain import EXAMPLE, analyse


class ControlTests(unittest.TestCase):
    def test_one_field_witness(self):
        report = analyse(EXAMPLE)
        self.assertEqual(report["controls_by_condition"], {"artefact": ["wheel", "guide"]})
        self.assertEqual(report["untested_conditions"], ["task"])

    def test_confounded_control(self):
        data = deepcopy(EXAMPLE)
        data["practice"][1]["context"].append({"field": "os", "value": "linux"})
        self.assertEqual(analyse(data)["controls_by_condition"], {})

    def test_false_alarm_and_missed_check(self):
        data = deepcopy(EXAMPLE)
        data["when"] = [{"field": "artefact", "value": "guide"}]
        report = analyse(data)
        self.assertEqual(report["missed"], ["wheel"])
        self.assertEqual(report["unnecessary"], ["guide"])

    def test_duplicates_do_not_count(self):
        data = deepcopy(EXAMPLE)
        data["practice"][0]["context"] = data["practice"][1]["context"][::-1]
        with self.assertRaises(ValueError):
            analyse(data)
