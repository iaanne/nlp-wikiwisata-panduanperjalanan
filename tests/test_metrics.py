import unittest

from wikiwisata.evaluation import metrics, retrieval_eval


class MetricTests(unittest.TestCase):
    def setUp(self):
        self.graded = {"a": 2, "c": 1}

    def test_results_from_pipeline_outputs(self):
        rows = [
            {
                "id": "q1",
                "retrieved_passage_ids": ["a", "b", "a", "c"],
            }
        ]
        rankings = retrieval_eval.results_from_rows(rows)
        self.assertEqual(rankings, {"q1": ["a", "b", "c"]})

    def test_precision_and_recall_use_fixed_k(self):
        ranked = ["a", "b", "c"]
        self.assertAlmostEqual(metrics.precision_at_k(ranked, self.graded, 3), 2 / 3)
        self.assertAlmostEqual(metrics.precision_at_k(ranked[:1], self.graded, 3), 1 / 3)
        self.assertAlmostEqual(metrics.recall_at_k(ranked, self.graded, 3), 1.0)
        self.assertAlmostEqual(metrics.recall_at_k(ranked[:1], self.graded, 3), 0.5)
        self.assertAlmostEqual(metrics.recall_at_k(ranked, self.graded, 1), 0.5)

    def test_ndcg_graded_gain(self):
        ranked = ["a", "b", "c"]
        # DCG = 3 + 0 + 1/2 = 3.5; IDCG = 3 + 1/log2(3)
        expected = 3.5 / (3 + 1 / 1.584962500721156)
        self.assertAlmostEqual(
            metrics.ndcg_at_k(ranked, self.graded, 3), expected, places=6
        )
        self.assertAlmostEqual(metrics.ndcg_at_k([], self.graded, 3), 0.0)

    def test_ndcg_penalises_relevant_at_lower_rank(self):
        self.assertGreater(
            metrics.ndcg_at_k(["a", "c"], self.graded, 2),
            metrics.ndcg_at_k(["c", "a"], self.graded, 2),
        )

    def test_reciprocal_rank(self):
        self.assertEqual(metrics.reciprocal_rank(["x", "a"], self.graded), 0.5)
        self.assertEqual(metrics.reciprocal_rank(["x", "a"], self.graded, k=1), 0.0)
        self.assertEqual(metrics.reciprocal_rank(["x"], self.graded), 0.0)

    def test_unjudged_ids_count_as_not_relevant(self):
        self.assertEqual(metrics.precision_at_k(["z"], self.graded, 1), 0.0)
        self.assertEqual(metrics.ndcg_at_k(["z"], self.graded, 1), 0.0)

    def test_evaluate_query_reports_all_ks(self):
        scores = metrics.evaluate_query(["a"], self.graded, (5, 10))
        for name in ("mrr", "precision@5", "recall@5", "ndcg@5", "ndcg@10"):
            self.assertIn(name, scores)


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.qrels = {"q1": {"a": 2, "b": 0}, "q2": {"c": 1}, "q3": {"d": 0}}
        self.questions = {
            "q1": {"id": "q1", "slice": "easy", "answerable": True},
            "q2": {"id": "q2", "slice": "easy", "answerable": True},
            "q3": {"id": "q3", "slice": "no_evidence", "answerable": False},
        }

    def test_zero_gold_questions_are_skipped(self):
        rankings = {"q1": ["a"], "q2": ["c"], "q3": ["d"]}
        rows = retrieval_eval.evaluate_rankings(
            rankings, self.qrels, self.questions, (5,)
        )
        self.assertEqual([row["question_id"] for row in rows], ["q1", "q2"])

    def test_summary_has_slice_and_all_rows(self):
        rankings = {"q1": ["a"], "q2": ["x"], "q3": ["d"]}
        rows = retrieval_eval.evaluate_rankings(
            rankings, self.qrels, self.questions, (5,)
        )
        summary = retrieval_eval.summarize(rows, (5,))
        by_slice = {row["slice"]: row for row in summary}
        self.assertEqual(by_slice["easy"]["n_questions"], 2)
        self.assertEqual(by_slice["all"]["n_questions"], 2)
        self.assertAlmostEqual(by_slice["easy"]["recall@5"], 0.5)
        self.assertAlmostEqual(by_slice["all"]["mrr"], 0.5)

    def test_results_from_rows_accepts_passage_ids_and_dedupes(self):
        rows = [
            {"question_id": "q1", "results": [{"chunk_id": "a"}, {"passage_id": "a"}]},
            {"id": "q2", "results": ["c", "c", "b"]},
        ]
        rankings = retrieval_eval.results_from_rows(rows)
        self.assertEqual(rankings["q1"], ["a"])
        self.assertEqual(rankings["q2"], ["c", "b"])


if __name__ == "__main__":
    unittest.main()
