import unittest

from reliability_lab.analysis import analyze_attempts, validate_attempt


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            {"task_id": "t1", "model": "alpha", "category": "coding", "trial": 1, "passed": True, "score": 1.0},
            {"task_id": "t1", "model": "alpha", "category": "coding", "trial": 2, "passed": False, "score": 0.0},
            {"task_id": "t2", "model": "alpha", "category": "reasoning", "trial": 1, "passed": True, "score": 0.8},
            {"task_id": "t1", "model": "beta", "category": "coding", "trial": 1, "passed": True, "score": 0.9},
        ]

    def test_reports_unstable_task(self):
        report = analyze_attempts(self.records, k=2)
        alpha = report["by_model"]["alpha"]
        self.assertEqual(alpha["unstable_task_ids"], ["t1"])
        self.assertEqual(alpha["tasks_with_at_least_k_trials"], 1)

    def test_reports_model_and_category_groups(self):
        report = analyze_attempts(self.records)
        self.assertEqual(set(report["by_model"]), {"alpha", "beta"})
        self.assertEqual(set(report["by_category"]), {"coding", "reasoning"})

    def test_requires_boolean_passed(self):
        invalid = dict(self.records[0], passed="yes")
        with self.assertRaises(ValueError):
            validate_attempt(invalid)

    def test_rejects_out_of_range_score(self):
        invalid = dict(self.records[0], score=1.5)
        with self.assertRaises(ValueError):
            validate_attempt(invalid)

    def test_requires_at_least_one_record(self):
        with self.assertRaises(ValueError):
            analyze_attempts([])


if __name__ == "__main__":
    unittest.main()
