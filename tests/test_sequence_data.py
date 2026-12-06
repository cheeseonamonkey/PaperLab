import gzip
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

import sequence_data


class SequenceDataTests(unittest.TestCase):
    def test_reference_uses_earlier_bars_and_sample_volatility(self):
        candles = []
        closes = []
        for i in range(130):
            close = 100 * math.exp((i * i) / 100000)
            closes.append(close)
            candles.append([i * 60, close, close * 1.01, close * .99, close, 60])
        row = sequence_data._reference_features(candles, 130 * 60, 60)[0]
        i = 70
        returns = [math.log(closes[j] / closes[j - 1]) * 1000 for j in range(i - 14, i + 1)]
        self.assertAlmostEqual(row[3], math.log(closes[i] / closes[i - 60]) * 1000)
        self.assertAlmostEqual(row[4], np.std(returns, ddof=1))

    def test_decision_windows_move_and_preserve_market_start_semantics(self):
        start = 120 * 60
        candles = [[i * 60, 100 + i, 101 + i, 99 + i, 100 + i, 60] for i in range(140)]
        market = {"slug": "test", "start": start, "ends": start + 900, "horizon": "15m",
                  "settlement": {"settlement": 1}, "display_history": {"history": [
                      {"timestamp": start, "longPrice": .4},
                      {"timestamp": start + 60, "longPrice": .6},
                      {"timestamp": start + 120, "longPrice": .7}]}}
        hour = {"start": start, "markets": [market], "exogenous_coinbase_1m": {"BTC": candles}}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'hours' / 'day').mkdir(parents=True)
            with gzip.open(root / 'hours' / 'day' / 'hour.json.gz', 'wt') as f:
                json.dump(hour, f)
            with patch.object(sequence_data, 'HOURS', root / 'hours'):
                sequence_data.build(root / 'out', steps=60, stride_15m=1)
            with np.load(root / 'out' / 'shard_00000.npz', allow_pickle=True) as data:
                self.assertEqual(data['times'].tolist(), [start + 60, start + 120, start + 180])
                first, second = data['x'][:2].astype(float)
                self.assertAlmostEqual(first[-1, 12], .4, places=3)
                self.assertAlmostEqual(second[-2, 12], .4, places=3)
                self.assertAlmostEqual(second[-1, 12], .6, places=3)
                self.assertAlmostEqual(second[-1, 14], .2, places=3)
                self.assertAlmostEqual(second[-1, 9], math.log(221 / 219) * 1000, delta=.1)
                self.assertAlmostEqual(second[-2, 10], 840 / 900, places=3)
                self.assertNotEqual(second[-1, 20], second[-2, 20])
                self.assertEqual(data['context'][1, 0], 1)
                self.assertEqual(second[-2, 18], 1)


if __name__ == '__main__':
    unittest.main()
