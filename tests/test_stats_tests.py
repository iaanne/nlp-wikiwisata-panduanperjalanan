import unittest

from wikiwisata.evaluation import stats_tests


class StatsTests(unittest.TestCase):
    def test_summarize_handles_single_value(self):
        self.assertEqual(
            stats_tests.summarize([1.0]),
            {"n": 1.0, "mean": 1.0, "std": 0.0},
        )
        self.assertEqual(stats_tests.summarize([]), {"n": 0.0, "mean": 0.0, "std": 0.0})

    def test_paired_bootstrap_identical_runs_is_neutral(self):
        values = [0.0, 1.0, 0.5, 0.25]
        result = stats_tests.paired_bootstrap(values, values, iterations=200)
        self.assertEqual(result["mean_difference"], 0.0)
        self.assertEqual(result["p_value"], 1.0)

    def test_paired_bootstrap_detects_consistent_gain(self):
        baseline = [1.0, 1.0, 1.0, 1.0, 1.0]
        treatment = [0.0, 0.0, 0.0, 0.0, 0.0]
        result = stats_tests.paired_bootstrap(baseline, treatment, iterations=500)
        self.assertEqual(result["mean_difference"], 1.0)
        self.assertGreater(result["ci_low"], 0.0)
        self.assertEqual(result["p_value"], 0.0)

    def test_bootstrap_is_reproducible_with_seed(self):
        baseline = [0.8, 0.6, 1.0, 0.4]
        treatment = [0.6, 0.6, 0.8, 0.4]
        first = stats_tests.paired_bootstrap(baseline, treatment, iterations=300)
        second = stats_tests.paired_bootstrap(baseline, treatment, iterations=300)
        self.assertEqual(first, second)

    def test_paired_differences_requires_equal_length(self):
        with self.assertRaises(ValueError):
            stats_tests.paired_differences([1.0], [1.0, 0.0])

    def test_compare_runs_reports_means(self):
        result = stats_tests.compare_runs("ndcg@5", [0.5, 0.5], [0.5, 0.25], iterations=100)
        self.assertEqual(result["metric"], "ndcg@5")
        self.assertEqual(result["baseline_mean"], 0.5)
        self.assertEqual(result["treatment_mean"], 0.375)


if __name__ == "__main__":
    unittest.main()
