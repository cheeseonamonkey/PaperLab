"""Series registry validation tests (families.py).

Example terms follow the exact typed shape served by the Polymarket US API,
verified against data/backfill/hours/2026-11-28/20.json.gz (BTC 15m and 1h)
and the 2026-11-29 probes documented in docs/MARKET_UNIVERSE.md.
"""
import unittest

import families
from families import UnknownSeries


def btc_terms(horizon="15m", start="2026-11-28T20:00:00Z"):
    """Typed terms for a verified open BTC window (gateway.polymarket.us)."""
    from datetime import datetime, timedelta, timezone
    s = datetime.fromisoformat(start.replace("Z", "+00:00"))
    e = s + timedelta(seconds=families.HORIZON_SECONDS[horizon])
    return {
        "asset": {"assetClass": "ASSET_CLASS_CRYPTO", "symbol": "btc"},
        "assetName": "",
        "contractMonth": "",
        "direction": "ASSET_PRICE_DIRECTION_UNSPECIFIED",
        "horizon": horizon,
        "indexSymbol": "BRTI",
        "marketType": "ASSET_PRICE_MARKET_TYPE_UP_DOWN",
        "nextWindowStart": e.isoformat().replace("+00:00", "Z"),
        "pendingPriceToBeat": None,
        "priceDecimals": 2,
        "priceToBeat": {"currency": "USD", "value": "59288.85"},
        "priceUnit": "",
        "rangeKind": "ASSET_PRICE_RANGE_KIND_UNSPECIFIED",
        "rangeLower": None,
        "rangeUpper": None,
        "settlementPrice": None,
        "strike": None,
        "windowStart": s.isoformat().replace("+00:00", "Z"),
        "windowEnd": e.isoformat().replace("+00:00", "Z"),
    }


def metals_terms(horizon="1h", start="2026-11-28T20:00:00Z"):
    """Terms shape for metals: Chainlink XAU/USD spot, 15m/1h only."""
    from datetime import datetime, timedelta, timezone
    s = datetime.fromisoformat(start.replace("Z", "+00:00"))
    e = s + timedelta(seconds=families.HORIZON_SECONDS[horizon])
    return {
        "asset": {"assetClass": "ASSET_CLASS_COMMODITY", "symbol": "gold"},
        "horizon": horizon,
        "indexSymbol": "",
        "marketType": "ASSET_PRICE_MARKET_TYPE_UP_DOWN",
        "priceDecimals": 2,
        "priceToBeat": {"currency": "USD", "value": "2640.30"},
        "windowStart": s.isoformat().replace("+00:00", "Z"),
        "windowEnd": e.isoformat().replace("+00:00", "Z"),
    }


class RegistryTests(unittest.TestCase):
    def test_registry_matches_market_universe_scope(self):
        # 20-series target: 4 crypto x 3 horizons + 2 metals + 2 energy x 2
        self.assertEqual(len(families.SERIES), 8)
        self.assertEqual(sum(len(s.horizons) for s in families.SERIES.values()), 20)
        self.assertEqual(families.SERIES["btc"].horizons, ("5m", "15m", "1h"))
        self.assertEqual(families.SERIES["gold"].horizons, ("15m", "1h"))
        self.assertEqual(families.SERIES["wti"].horizons, ("15m", "1h"))
        self.assertEqual(families.SERIES["natgas"].horizons, ("15m", "1h"))

    def test_live_terms_facts_and_verified_boundaries(self):
        snap = {row["asset"]: row for row in families.registry_snapshot()["series"]}
        self.assertEqual(snap["gold"]["class_enum"], "ASSET_CLASS_COMMODITY")
        self.assertEqual(snap["wti"]["index_symbol"], "")
        self.assertEqual(snap["sol"]["price_decimals"], 4)
        self.assertEqual(snap["xrp"]["price_decimals"], 5)
        self.assertEqual(snap["silver"]["price_decimals"], 3)
        self.assertEqual(snap["natgas"]["price_decimals"], 4)
        self.assertEqual(len(families.FIRST_VERIFIED), 20)
        for asset, series in families.SERIES.items():
            for horizon in series.horizons:
                self.assertIn((asset, horizon), families.FIRST_VERIFIED)
                self.assertGreater(families.first_verified(asset, horizon), 0)

    def test_prefixes_are_unique_and_match_documented_list(self):
        pmap = families.prefix_map()
        expected = {"cpc-": "btc", "cpceth-": "eth", "cpcsol-": "sol", "cpcxrp-": "xrp",
                    "cpausp-": "gold", "cpagsp-": "silver", "cpwtif-": "wti", "cpngf-": "natgas"}
        self.assertEqual({k: v.asset for k, v in pmap.items()}, expected)

    def test_settlement_statistic_and_schedule(self):
        self.assertEqual(families.SERIES["btc"].statistic, "60x1s_index_average")
        self.assertEqual(families.SERIES["gold"].statistic, "single_spot_print")
        self.assertEqual(families.SERIES["wti"].statistic, "single_futures_mid_print")
        # Rule text says "at least"/"at or above" its open for every family:
        # an exact tie settles Up everywhere.
        for asset in families.SERIES:
            self.assertEqual(families.SERIES[asset].tie_rule, "tie_settles_up")
        snap = {row["asset"]: row for row in families.registry_snapshot()["series"]}
        self.assertEqual(snap["btc"]["schedule_type"], "continuous")
        self.assertEqual(snap["gold"]["schedule_type"], "session")
        self.assertEqual(snap["btc"]["settlement_statistic"], "60x1s_index_average")
        self.assertEqual(snap["btc"]["tie_rule"], "tie_settles_up")
        self.assertEqual(snap["wti"]["reference"], "Chainlink WTI futures mid")

    def test_series_for_slug_resolves_and_rejects_unknown_prefix(self):
        self.assertIs(families.series_for_slug("cpc-btc-updown-15m-2026-11-28-2000z").asset, "btc")
        self.assertIs(families.series_for_slug("cpausp-gold-updown-15m-2026-11-28-2000z").asset, "gold")
        with self.assertRaises(UnknownSeries):
            families.series_for_slug("zzz-btc-updown-15m-2026-11-28-2000z")
        with self.assertRaises(UnknownSeries):
            # "cpc" without the hyphen is a different (unregistered) prefix.
            families.series_for_slug("cpcX-btc-updown-15m-2026-11-28-2000z")

    def test_slug_for_window_matches_existing_btc_convention(self):
        # Same convention as feeds.window_slug / backfill.slug for BTC.
        from datetime import datetime, timezone
        start = int(datetime(2026, 11, 28, 20, 0, tzinfo=timezone.utc).timestamp())
        self.assertEqual(families.slug_for_window("btc", "15m", start),
                         "cpc-btc-updown-15m-2026-11-28-2000z")
        self.assertEqual(families.slug_for_window("eth", "1h", start),
                         "cpceth-eth-updown-1h-2026-11-28-2000z")
        with self.assertRaises(UnknownSeries):
            families.slug_for_window("gold", "5m", start)

    def test_parse_slug_roundtrip_all_families(self):
        from datetime import datetime, timezone
        import families as F
        start = int(datetime(2026, 11, 28, 20, 0, tzinfo=timezone.utc).timestamp())
        for asset, hz in (("btc","15m"),("eth","5m"),("sol","1h"),("xrp","15m"),
                           ("gold","1h"),("silver","15m"),("wti","1h"),("natgas","15m")):
            slug = F.slug_for_window(asset, hz, start)
            self.assertEqual(F.parse_slug(slug), (asset, hz, start))
            self.assertEqual(F.horizon_of(slug), hz)

    def test_parse_slug_rejects_unknown_shapes(self):
        from families import UnknownSeries
        import families as F
        with self.assertRaises(UnknownSeries):
            F.parse_slug("zzz-btc-updown-15m-2026-11-28-2000z")
        with self.assertRaises(UnknownSeries):
            F.parse_slug("cpc-btc-updown-15m-not-a-stampz")
        with self.assertRaises(UnknownSeries):
            F.parse_slug("cpc-eth-updown-15m-2026-11-28-2000z")

    def test_horizon_of_rejects_unknown_series(self):
        from families import UnknownSeries
        import families as F
        with self.assertRaises(UnknownSeries):
            F.horizon_of("zzz-btc-updown-15m-2026-11-28-2000z")


class ValidateTermsTests(unittest.TestCase):
    def test_verified_btc_15m_terms_pass(self):
        terms = btc_terms("15m")
        series = families.validate_market_terms(terms, "btc", "15m")
        self.assertEqual(series.index_symbol, "BRTI")
        self.assertEqual(series.ticker, "btc")

    def test_verified_btc_1h_terms_pass(self):
        self.assertEqual(families.validate_market_terms(btc_terms("1h"), "btc", "1h").asset, "btc")

    def test_unknown_slug_prefix_rejected(self):
        with self.assertRaises(UnknownSeries):
            # An unregistered slug prefix is a hard ingest failure.
            families.validate_market_terms(btc_terms(), "btc", "15m",
                                           slug="zzzz-btc-updown-15m-2026-11-28-2000z")
        with self.assertRaises(UnknownSeries):
            # A registered prefix for a different asset than the terms: reject.
            families.validate_market_terms(btc_terms(), "btc", "15m",
                                           slug="cpceth-eth-updown-15m-2026-11-28-2000z")

    def test_unknown_terms_asset_symbol_rejected(self):
        terms = btc_terms()
        terms["asset"] = {"assetClass": "ASSET_CLASS_CRYPTO", "symbol": "doge"}
        with self.assertRaises(UnknownSeries):
            families.validate_market_terms(terms, "doge", "15m")

    def test_eth_market_with_mismatched_terms_fails(self):
        # ETH market terms handed to the BTC series identity: reject.
        eth_terms = btc_terms()
        eth_terms["asset"] = {"assetClass": "ASSET_CLASS_CRYPTO", "symbol": "eth"}
        eth_terms["indexSymbol"] = "ETHUSD_RTI"
        with self.assertRaises(UnknownSeries):
            families.validate_market_terms(eth_terms, "btc", "15m")
        # And a BTC terms object claiming the ETH series identity: reject.
        with self.assertRaises(UnknownSeries):
            families.validate_market_terms(btc_terms(), "eth", "15m")

    def test_horizon_mismatch_fails(self):
        with self.assertRaises(ValueError):
            families.validate_market_terms(btc_terms("15m"), "btc", "1h")

    def test_window_length_mismatch_fails(self):
        terms = btc_terms("15m")
        terms["windowEnd"] = "2026-11-28T21:00:00Z"  # claims 1h span on a 15m market
        with self.assertRaises(ValueError):
            families.validate_market_terms(terms, "btc", "15m")

    def test_index_symbol_mismatch_fails(self):
        terms = btc_terms()
        terms["indexSymbol"] = "COINBASE_SPOT"
        with self.assertRaises(ValueError):
            families.validate_market_terms(terms, "btc", "15m")

    def test_asset_class_mismatch_fails(self):
        terms = btc_terms()
        terms["asset"]["assetClass"] = "ASSET_CLASS_ENERGY"
        with self.assertRaises(ValueError):
            families.validate_market_terms(terms, "btc", "15m")

    def test_market_type_mismatch_fails(self):
        terms = btc_terms()
        terms["marketType"] = "ASSET_PRICE_MARKET_TYPE_RANGE"
        with self.assertRaises(ValueError):
            families.validate_market_terms(terms, "btc", "15m")

    def test_price_to_beat_missing_or_invalid_fails(self):
        for bad in (None, {}, {"currency": "USD"}, {"value": "59288.85"},
                    {"currency": "EUR", "value": "59288.85"},
                    {"currency": "USD", "value": "-1"}, {"currency": "USD", "value": "0"},
                    {"currency": "USD", "value": "abc"}):
            terms = btc_terms()
            terms["priceToBeat"] = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                families.validate_market_terms(terms, "btc", "15m")

    def test_missing_terms_object_fails(self):
        for bad in (None, {}, [], "BRTI"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                families.validate_market_terms(bad, "btc", "15m")

    def test_unregistered_horizon_combination_rejected(self):
        # Metals 5m is not verified: unknown asset/horizon combination.
        with self.assertRaises(UnknownSeries):
            families.validate_market_terms(metals_terms("5m"), "gold", "5m")

    def test_metals_terms_pass_for_registered_horizons(self):
        self.assertEqual(families.validate_market_terms(metals_terms("1h"), "gold", "1h").asset, "gold")
        self.assertEqual(families.validate_market_terms(metals_terms("15m"), "gold", "15m").asset, "gold")

    def test_negative_or_missing_price_decimals_fails(self):
        for bad in (-1, "2", None, 2.5):
            terms = btc_terms()
            terms["priceDecimals"] = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                families.validate_market_terms(terms, "btc", "15m")

    def test_unexpected_direction_fails(self):
        terms = btc_terms()
        terms["direction"] = "ASSET_PRICE_DIRECTION_UP_ONLY"
        with self.assertRaises(ValueError):
            families.validate_market_terms(terms, "btc", "15m")

    def test_validation_is_pure(self):
        # No network, no wall clock: same inputs, same result.
        terms = btc_terms("1h")
        one = families.validate_market_terms(terms, "btc", "1h")
        two = families.validate_market_terms(terms, "btc", "1h")
        self.assertEqual(one, two)


if __name__ == "__main__":
    unittest.main()
