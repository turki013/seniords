import unittest
import numpy as np
from dstk import stats, timeseries

class MetricEdgeTests(unittest.TestCase):
    def test_wape_zero_actual_nonzero_prediction(self):
        with self.assertRaisesRegex(ValueError, 'WAPE undefined'):
            timeseries.wape([0, 0], [1, 2])

    def test_wape_zero_actual_zero_prediction(self):
        with self.assertRaisesRegex(ValueError, 'WAPE undefined'):
            timeseries.wape([0, 0], [0, 0])

    def test_wape_regular_and_signed_actual(self):
        self.assertAlmostEqual(timeseries.wape([100, 100], [90, 120]), 15)
        self.assertAlmostEqual(timeseries.wape([-2, 2], [-1, 2]), 25)

    def test_bootstrap_positive_infinity(self):
        with self.assertRaisesRegex(ValueError, 'infinite'):
            stats.bootstrap_ci([1, np.inf], n_boot=100)

    def test_bootstrap_negative_infinity(self):
        with self.assertRaisesRegex(ValueError, 'infinite'):
            stats.bootstrap_ci([1, -np.inf], n_boot=100)

    def test_bootstrap_all_nan(self):
        with self.assertRaisesRegex(ValueError, 'no finite values'):
            stats.bootstrap_ci([np.nan, np.nan], n_boot=100)

    def test_bootstrap_finite_with_nan(self):
        x = stats.bootstrap_ci([1, np.nan, 2, 3], n_boot=100, seed=1)
        self.assertEqual(x, stats.bootstrap_ci([1, 2, 3], n_boot=100, seed=1))
        self.assertEqual(x[0], 2.0)

if __name__ == '__main__':
    unittest.main()
