"""Regression tests for matched observations in the split-leakage diagnostic."""
import unittest

import numpy as np
from sklearn.base import BaseEstimator

from dstk.splitgap import split_leakage_gap


class RecordingRegressor(BaseEstimator):
    fits = []
    predictions = []

    def fit(self, X, y):
        type(self).fits.append(np.asarray(X)[:, 0].astype(int))
        return self

    def predict(self, X):
        type(self).predictions.append(np.asarray(X)[:, 0].astype(int))
        return np.zeros(len(X))


class MatchedSplitTests(unittest.TestCase):
    def run_gap(self, groups, seed=13):
        RecordingRegressor.fits = []
        RecordingRegressor.predictions = []
        rows = np.arange(len(groups))
        return split_leakage_gap(
            RecordingRegressor(), rows[:, None], rows + 1, groups,
            lambda y, p: np.abs(y - p), seed=seed, n_repeats=4,
        )

    def test_uneven_groups_have_identical_test_rows_and_equal_training_sizes(self):
        groups = np.repeat(np.arange(12), [1, 3, 7, 2, 4, 8, 3, 9, 2, 5, 1, 6])
        result = self.run_gap(groups)
        for i in range(4):
            random_train, group_train = RecordingRegressor.fits[2*i:2*i+2]
            random_test, group_test = RecordingRegressor.predictions[2*i:2*i+2]
            np.testing.assert_array_equal(random_test, group_test)
            self.assertEqual(len(random_train), len(group_train))
            self.assertFalse(np.intersect1d(random_train, group_test).size)
            self.assertFalse(np.intersect1d(group_train, group_test).size)
            self.assertFalse(np.intersect1d(groups[group_train], groups[group_test]).size)
            self.assertEqual(result["test_row_counts"][i], len(group_test))
            self.assertEqual(result["train_row_counts"][i], len(group_train))
            self.assertEqual(result["random_overlap_group_counts"][i],
                             len(np.intersect1d(groups[random_train], groups[group_test])))
        # Predictions are zero: test-set difficulty must not produce a gap.
        self.assertEqual(result["gap"], 0.0)

    def test_singletons_have_identical_training_rows_and_no_group_overlap(self):
        result = self.run_gap(np.arange(30))
        for first, second in zip(RecordingRegressor.fits[::2], RecordingRegressor.fits[1::2]):
            np.testing.assert_array_equal(first, second)
        self.assertEqual(result["random_overlap_group_counts"], [0] * 4)
        self.assertEqual(result["gap"], 0.0)

    def test_repeated_groups_are_exposed_only_to_the_random_arm(self):
        groups = np.repeat(np.arange(20), 5)
        first = self.run_gap(groups)
        first_tests = [x.copy() for x in RecordingRegressor.predictions]
        second = self.run_gap(groups)
        self.assertEqual(first, second)
        self.assertTrue(any(first["random_overlap_group_counts"]))
        for a, b in zip(first_tests, RecordingRegressor.predictions):
            np.testing.assert_array_equal(a, b)


if __name__ == "__main__":
    unittest.main()
