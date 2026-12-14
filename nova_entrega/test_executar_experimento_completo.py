import unittest

import pandas as pd

from executar_experimento_completo import build_observation_register


class ObservationRegisterTests(unittest.TestCase):
    def setUp(self):
        combinations = [
            (-1, -1, -1),
            (1, -1, -1),
            (-1, 1, -1),
            (1, 1, -1),
            (-1, -1, 1),
            (1, -1, 1),
            (-1, 1, 1),
            (1, 1, 1),
        ]
        self.sample = pd.DataFrame(
            [
                {
                    "Student_ID": f"student-{index}",
                    "A": a,
                    "B": b,
                    "C": c,
                    "GPA_Delta": 0.1,
                }
                for index, (a, b, c) in enumerate(combinations)
            ]
        )

    def test_records_all_cells_without_fabricating_execution_order(self):
        register = build_observation_register(self.sample, "run-1", "hash")

        self.assertEqual(len(register), 8)
        self.assertEqual(register["analysis_processing_order"].tolist(), list(range(1, 9)))
        self.assertEqual(register["treatment_yates"].tolist(), [
            "(1)", "a", "b", "ab", "c", "ac", "bc", "abc"
        ])
        self.assertTrue(register["experiment_execution_order"].isna().all())
        self.assertEqual(
            set(register["execution_order_status"]),
            {"not_recorded_in_source"},
        )

    def test_rejects_duplicate_observation_units(self):
        duplicated = pd.concat([self.sample, self.sample.iloc[[0]]], ignore_index=True)

        with self.assertRaisesRegex(ValueError, "Student_ID"):
            build_observation_register(duplicated, "run-1", "hash")

    def test_rejects_incomplete_factorial(self):
        incomplete = self.sample.iloc[:-1].copy()

        with self.assertRaisesRegex(ValueError, "oito combinações"):
            build_observation_register(incomplete, "run-1", "hash")


if __name__ == "__main__":
    unittest.main()
