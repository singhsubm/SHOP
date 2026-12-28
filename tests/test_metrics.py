import unittest

from reliability_lab.metrics import bootstrap_mean_interval, pass_at_k, wilson_interval


class WilsonIntervalTests(unittest.TestCase):
    def test_all_successes_has_upper_bound_one(self):
        low, high = wilson_interval(10, 10)
        self.assertGreater(low, 0.7)
        self.assertEqual(high, 1.0)

    def test_all_failures_has_lower_bound_zero(self):
        low, high = wilson_interval(0, 8)
        self.assertEqual(low, 0.0)
        self.assertLess(high, 0.5)

    def test_rejects_invalid_counts(self):
        with self.assertRaises(ValueError):
            wilson_interval(5, 4)
        with self.assertRaises(ValueError):
            wilson_interval(0, 0)


class PassAtKTests(unittest.TestCase):
    def test_pass_at_one(self):
        self.assertAlmostEqual(pass_at_k(5, 2, 1), 0.4)

    def test_pass_at_k_is_one_when_failures_fewer_than_k(self):
        self.assertEqual(pass_at_k(5, 4, 2), 1.0)

    def test_rejects_k_larger_than_sample(self):
        with self.assertRaises(ValueError):
            pass_at_k(2, 1, 3)


class BootstrapTests(unittest.TestCase):
    def test_is_reproducible(self):
        first = bootstrap_mean_interval([0.2, 0.5, 0.9], seed=12)
        second = bootstrap_mean_interval([0.2, 0.5, 0.9], seed=12)
        self.assertEqual(first, second)

    def test_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            bootstrap_mean_interval([])


if __name__ == "__main__":
    unittest.main()
