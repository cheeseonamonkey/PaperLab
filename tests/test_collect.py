"""Collection-path generalization tests (feeds/backfill assets, per-series references)."""
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import backfill
import families
import feeds


def _terms(asset, horizon, index_symbol, start="2026-11-28T20:00:00Z"):
    from datetime import datetime, timedelta, timezone
    s = datetime.fromisoformat(start.replace("Z", "+00:00"))
    e = s + timedelta(seconds=families.HORIZON_SECONDS[horizon])
    return {
        "asset": {"assetClass": "ASSET_CLASS_CRYPTO" if families.SERIES[asset].family_class == "crypto" else "ASSET_CLASS_METALS",
                  "symbol": asset},
        "horizon": horizon, "indexSymbol": index_symbol,
        "marketType": "ASSET_PRICE_MARKET_TYPE_UP_DOWN",
        "priceDecimals": 2,
        "priceToBeat": {"currency": "USD", "value": "60000.00" if asset == "btc" else "2640.30"},
        "windowStart": s.isoformat().replace("+00:00", "Z"),
        "windowEnd": e.isoformat().replace("+00:00", "Z"),
    }


def _market_record(slug, asset, status="collected", start=1794636000, horizon="15m"):
    return {"slug": slug, "horizon": horizon, "asset": asset, "start": start,
            "ends": start + 900, "status": status}


class SlugTests(unittest.TestCase):
    def test_window_slug_default_is_byte_identical_btc(self):
        from datetime import datetime, timezone
        start = int(datetime(2026, 11, 28, 20, 0, tzinfo=timezone.utc).timestamp())
        self.assertEqual(feeds.window_slug(start, "15m"), "cpc-btc-updown-15m-2026-11-28-2000z")

    def test_window_slug_resolves_non_btc_assets(self):
        from datetime import datetime, timezone
        start = int(datetime(2026, 11, 28, 20, 0, tzinfo=timezone.utc).timestamp())
        self.assertEqual(feeds.window_slug(start, "1h", "eth"),
                         "cpceth-eth-updown-1h-2026-11-28-2000z")
        self.assertEqual(feeds.window_slug(start, "15m", "gold"),
                         "cpausp-gold-updown-15m-2026-11-28-2000z")
        with self.assertRaises(families.UnknownSeries):
            feeds.window_slug(start, "5m", "gold")

    def test_usfeed_accepts_registered_and_rejects_unregistered(self):
        for asset, hz in (("btc", "15m"), ("eth", "5m"), ("gold", "1h"), ("natgas", "15m")):
            feed = feeds.USFeed(hz, asset)
            self.assertEqual(feed.asset, asset)
            self.assertEqual(feed.period, families.HORIZON_SECONDS[hz])
        with self.assertRaises(ValueError):
            feeds.USFeed("5m", "gold")
        with self.assertRaises(ValueError):
            feeds.USFeed("15m", "doge")


class MarketValidationTests(unittest.TestCase):
    def test_market_validates_terms_and_stamps_asset(self):
        start = 1794636000
        symbol = families.slug_for_window("gold", "1h", start)
        meta = {"market": {"assetPriceTerms": _terms("gold", "1h", "XAU/USD")}}

        def fake_get(path, params=None, missing_ok=False):
            if path == "/v1/market/slug/" + symbol:
                return meta
            if path == "/v1/price-history":
                return {"history": []}
            return None

        with patch.object(backfill, "get", side_effect=fake_get):
            record = backfill.market(start, "1h", 3600, require_settlement=False, asset="gold")
        self.assertEqual(record["status"], "collected")
        self.assertEqual(record["asset"], "gold")

    def test_market_rejects_wrong_family_terms(self):
        # gold terms presented as a btc window must hard-fail, not mis-collect
        start = 1794636000
        slug = "cpc-btc-updown-15m-2026-11-28-2000z"
        meta = {"market": {"assetPriceTerms": _terms("gold", "15m", "XAU/USD")}}
        with patch.object(backfill, "get", return_value=meta):
            with self.assertRaises(ValueError):
                backfill.market(start, "15m", 900, require_settlement=False, asset="btc")


class CollectHourTests(unittest.TestCase):
    def test_hour_file_carries_multi_asset_markets_and_observations_key_by_slug(self):
        start, end = 1794636000, 1794636000 + 3600
        metals_meta = {"market": {"assetPriceTerms": _terms("gold", "15m", "XAU/USD")}}
        btc_meta = {"market": {"assetPriceTerms": _terms("btc", "15m", "BRTI")}}

        def fake_market(t, horizon, period, require_settlement=True, asset="btc"):
            meta = metals_meta if asset == "gold" else btc_meta
            history = []
            for i in range(4):
                ts = t + 120 + i * 60
                if ts < t + period:
                    history.append({"timestamp": ts, "longPrice": 0.55 + i * 0.01})
            return {"slug": families.slug_for_window(asset, horizon, t),
                    "horizon": horizon, "asset": asset, "start": t,
                    "ends": t + period, "status": "collected", "metadata": meta,
                    "display_history": {"history": history}, "settlement": None}

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            gold_slug = families.slug_for_window("gold", "15m", start)
            btc_slug = families.slug_for_window("btc", "15m", start)
            with patch.object(backfill, "ROOT", root), \
                 patch.object(backfill, "market", side_effect=fake_market), \
                 patch.object(backfill, "exogenous", return_value={"BTC": []}):
                path, missing, total = backfill.collect_hour(
                    start, end, require_settlement=False,
                    assets=("btc", "gold"), horizons=(("15m", 900),))
            self.assertEqual(total, 8)
            self.assertEqual(missing, 0)
            with gzip.open(path, "rt", encoding="utf-8") as stream:
                hour = json.load(stream)
            slugs = {m["slug"] for m in hour["markets"]}
            # all four btc windows + all four gold windows expected, first is ours
            self.assertIn(gold_slug, slugs)
            self.assertIn(btc_slug, slugs)
            # legacy list reference applies to btc only
            rows = backfill.observations(hour, [{"timestamp": start + i * 60, "close": 60000 + i} for i in range(30)])
            by_asset = {}
            for row in rows:
                contract = next(m for m in hour["markets"] if m["slug"] == row["slug"])
                by_asset.setdefault(contract["asset"], []).append(row)
            self.assertIn("btc", by_asset)
            self.assertIn("gold", by_asset)
            btc_row, gold_row = by_asset["btc"][0], by_asset["gold"][0]
            self.assertIsNotNone(btc_row["features"]["strike_distance"])
            # gold kept a legacy-list reference => no gold reference => missing strike math
            self.assertIsNone(gold_row["features"]["strike_distance"])
            # per-asset dict reference gives gold its own math
            rows2 = backfill.observations(hour, {"gold": [{"timestamp": start + i * 60, "close": 2650 + i} for i in range(30)]})
            gold_row2 = next(r for r in rows2 if r["slug"] == gold_slug)
            self.assertIsNotNone(gold_row2["features"]["strike_distance"])


if __name__ == "__main__":
    unittest.main()
