"""Series registry for the Polymarket US multi-asset universe.

One entry per recurring (asset, class, horizon) series. The registry is the
single source of truth for series identity, per docs/STORAGE.md section 1:
collect-time validation must confirm each market's typed ``assetPriceTerms``
against this table. An unknown slug prefix, an unknown asset, or terms that
disagree with the registry is a hard ingest failure, never a silent
reassignment. The live API, not this table, is authoritative about what is
currently listed; this table governs what may be ingested.

Status: wired into the ingest gates. feeds.USFeed and backfill.market validate
typed assetPriceTerms against this table; window slugs derive from it. All 20
series were confirmed reachable by bounded live probes on 2026-11-29/30, with
first verified starts in FIRST_VERIFIED. Non-BTC collection is still gated OFF
(backfill.ENABLED_ASSETS = ("btc",)) pending P3 state lifecycle work.
Scope matches docs/MARKET_UNIVERSE.md (verified probes, 2026-11-29):

- Crypto 5m/15m/1h observed for BTC/ETH/SOL/XRP (CF Benchmarks RTIs).
- Metals 15m/1h observed for gold/silver (Chainlink XAU/XAG spot).
- Energy 15m/1h observed for WTI/natural gas (Chainlink futures mid).
- No 5m metals (not verified); no 5m energy (oil/gas FAQ); 4h crypto
  excluded (404 probes); daily products are outside the target.

The BTC entry additionally records the exact contract-terms wording verified
in the 2026-11-28 archive (60-sample 1-minute BRTI average, 2 decimals, tie
settles Up). The official `/v1/markets/{slug}/settlement` endpoint remains
the sole 0/1 outcome source for every series.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone

API = "https://gateway.polymarket.us"

HORIZON_SECONDS = {"5m": 300, "15m": 900, "1h": 3600}
HORIZON_ORDER = ("5m", "15m", "1h")

_CLASS_BY_ENUM = {
    "ASSET_CLASS_CRYPTO": "crypto",
    "ASSET_CLASS_METALS": "metals",
    "ASSET_CLASS_ENERGY": "energy",
    "ASSET_CLASS_COMMODITY": "commodity",
}
# Live terms put both metals and energy under ASSET_CLASS_COMMODITY; the
# family distinction is registry metadata, not an API enum (2026-11-29 probe).
_ENUM_BY_CLASS = {
    "crypto": "ASSET_CLASS_CRYPTO",
    "metals": "ASSET_CLASS_COMMODITY",
    "energy": "ASSET_CLASS_COMMODITY",
}
_PRICE_DECIMALS = {"btc":2,"eth":2,"sol":4,"xrp":5,"gold":2,"silver":3,"wti":2,"natgas":4}
# Earliest window confirmed reachable by bounded, validated slug probes on
# 2026-11-29/30. These are NOT proof of first listing; they are conservative
# archive starts. Session gaps mean a later probe can be absent even when an
# earlier one succeeds, so each series was probed independently.
FIRST_VERIFIED = {
    ("btc","5m"):"2026-10-23T15:00:00Z", ("btc","15m"):"2026-09-23T15:00:00Z",
    ("btc","1h"):"2026-09-22T15:00:00Z",
    ("eth","5m"):"2026-10-23T15:00:00Z", ("eth","15m"):"2026-10-16T15:00:00Z",
    ("eth","1h"):"2026-10-16T15:00:00Z",
    ("sol","5m"):"2026-10-23T15:00:00Z", ("sol","15m"):"2026-10-23T15:00:00Z",
    ("sol","1h"):"2026-10-24T15:00:00Z",
    ("xrp","5m"):"2026-10-23T15:00:00Z", ("xrp","15m"):"2026-10-16T15:00:00Z",
    ("xrp","1h"):"2026-10-16T15:00:00Z",
    ("gold","15m"):"2026-10-26T15:00:00Z", ("gold","1h"):"2026-10-26T15:00:00Z",
    ("silver","15m"):"2026-10-26T15:00:00Z", ("silver","1h"):"2026-10-26T15:00:00Z",
    ("wti","15m"):"2026-11-19T15:00:00Z", ("wti","1h"):"2026-11-19T15:00:00Z",
    ("natgas","15m"):"2026-11-19T15:00:00Z", ("natgas","1h"):"2026-11-19T15:00:00Z",
}

# Settlement statistic and tie rule per family class. Crypto: 60-sample
# 1-minute index average per boundary, rounded to priceDecimals. Metals:
# single Chainlink spot observation at the boundary. Energy: single Chainlink
# front-month futures mid-price observation at the boundary. Event-page rule
# text for every family says "at least" / "at or above" its open, so an
# exact tie settles Up everywhere (crypto verified in the 2026-11-28 BTC
# archive; metals/energy wording from the 2026-11-29 event-page probes —
# reconfirm on each series' first live collect).
STATISTICS = {
    "crypto": "60x1s_index_average",
    "metals": "single_spot_print",
    "energy": "single_futures_mid_print",
}
TIE_RULES = {family: "tie_settles_up" for family in STATISTICS}



@dataclass(frozen=True)
class Series:
    """One recurring (asset, class, horizon) product on Polymarket US."""

    asset: str          # registry asset id: btc, eth, sol, xrp, gold, silver, wti, natgas
    family_class: str   # crypto | metals | energy
    horizons: tuple     # subset of HORIZON_ORDER verified on 2026-11-29
    prefix: str         # public gateway market slug prefix, e.g. "cpc-"
    index_symbol: str   # expected assetPriceTerms.indexSymbol
    reference: str      # settlement reference source (display only)
    statistic: str      # STATISTICS key: settlement statistic for this class
    tie_rule: str       # TIE_RULES semantics for this class
    ticker: str = ""    # CoinDesk-style USD ticker or "" when none
    example_slug: str = ""  # literal slug served by the live API probe
    api_asset_id: str = ""  # asset-prices API id, e.g. "crypto:btc" / "commodity:gold"


def _series(asset, family_class, horizons, prefix, index_symbol, reference, ticker="", example_slug=""):
    api_asset_id = ("crypto:" if family_class == "crypto" else "commodity:") + asset
    return Series(asset, family_class, tuple(
        h for h in HORIZON_ORDER if h in horizons), prefix, index_symbol, reference,
        STATISTICS[family_class], TIE_RULES[family_class], ticker, example_slug, api_asset_id)


SERIES: dict = {
    s.asset: s for s in (
        _series("btc", "crypto", ("15m", "1h", "5m"), "cpc-", "BRTI", "CF Benchmarks BRTI",
                "btc", "cpc-btc-updown-15m-2026-11-28-2000z"),
        _series("eth", "crypto", ("5m", "15m", "1h"), "cpceth-", "ETHUSD_RTI", "CF Benchmarks ETHUSD_RTI",
                "eth"),
        _series("sol", "crypto", ("5m", "15m", "1h"), "cpcsol-", "SOLUSD_RTI", "CF Benchmarks SOLUSD_RTI",
                "sol"),
        _series("xrp", "crypto", ("5m", "15m", "1h"), "cpcxrp-", "XRPUSD_RTI", "CF Benchmarks XRPUSD_RTI",
                "xrp"),
        _series("gold", "metals", ("15m", "1h"), "cpausp-", "", "Chainlink XAU/USD spot"),
        _series("silver", "metals", ("15m", "1h"), "cpagsp-", "", "Chainlink XAG/USD spot"),
        _series("wti", "energy", ("15m", "1h"), "cpwtif-", "", "Chainlink WTI futures mid"),
        _series("natgas", "energy", ("15m", "1h"), "cpngf-", "",
                "Chainlink natural-gas futures mid"),
    )
}


def prefix_map() -> dict:
    """slug-prefix -> Series; prefixes are unique, so the map is lossless."""
    result = {}
    for s in SERIES.values():
        if s.prefix in result:
            raise RuntimeError("Duplicate slug prefix in registry: " + s.prefix)
        result[s.prefix] = s
    return result


_PREFIXES: dict = prefix_map()


def example_slug(asset: str, horizon: str) -> str:
    """Synthetic example slug for a series/horizon pair."""
    return "%s%s-updown-%s-YYYY-MM-DD-HHMMz" % (SERIES[asset].prefix, asset, horizon)


def api_asset_id(asset: str) -> str:
    """asset-prices API id for a registered asset (e.g. "crypto:btc")."""
    series = SERIES[asset]
    return series.api_asset_id


def parse_slug(slug: str):
    """(asset, horizon, start_ts) for a registry slug; unknown shape raises UnknownSeries."""
    series = series_for_slug(slug)  # validates slug prefix
    stamp = slug[-16:]
    try:
        start = int(datetime.strptime(stamp, "%Y-%m-%d-%H%Mz").replace(tzinfo=timezone.utc).timestamp())
    except ValueError:
        raise UnknownSeries("Unparseable registry slug stamp: " + slug) from None
    mid = slug[len(series.prefix):-16].rstrip("-")
    tokens = mid.split("-")
    if len(tokens) != 3 or tokens[0] != series.asset or tokens[1] != "updown":
        raise UnknownSeries("Slug does not match registry shape: " + slug)
    horizon = tokens[2]
    if horizon not in HORIZON_SECONDS:
        raise UnknownSeries("Slug carries unsupported horizon: " + slug)
    return series.asset, horizon, start


def horizon_of(slug: str) -> str:
    """Horizon token ("5m" | "15m" | "1h") for a registry slug."""
    return parse_slug(slug)[1]


def series_for_slug(slug: str) -> Series:
    """Registry row for a slug by its longest-prefix match; unknown prefix raises."""
    for prefix in sorted(_PREFIXES, key=len, reverse=True):
        if slug.startswith(prefix):
            return _PREFIXES[prefix]
    raise UnknownSeries("No registered series prefix matches slug: " + slug)


def series_for_terms(terms: dict) -> Series:
    """Resolve the registry row from typed assetPriceTerms alone."""
    asset_enum = (terms.get("asset") or {}).get("symbol")
    if not isinstance(asset_enum, str):
        raise UnknownSeries("assetPriceTerms.asset.symbol missing")
    symbol = _SYMBOL_ALIAS.get(asset_enum.lower(), asset_enum.lower())
    series = SERIES.get(symbol)
    if series is None:
        raise UnknownSeries("No registered series for terms asset symbol: %r" % (asset_enum,))
    return series


# assetPriceTerms.asset.symbol spellings -> registry asset id. Crypto symbols
# already match; metals/energy terms spellings are case-insensitive aliases.
_SYMBOL_ALIAS = {
    "xauusd": "gold",
    "xau": "gold",
    "xagusd": "silver",
    "xag": "silver",
    "wtif": "wti",
    "ngf": "natgas",
    "naturalgas": "natgas",
    "natural-gas": "natgas",
}

class UnknownSeries(ValueError):
    """Slug prefix or terms asset is not in the registry (hard ingest failure)."""


def validate_market_terms(terms, asset, horizon, slug=None) -> Series:
    """Validate typed ``assetPriceTerms`` against the registry.

    `terms` is the raw ``assetPriceTerms`` object from
    ``GET /v1/market/slug/{slug}`` (already parsed JSON; may be None when the
    market response omitted it). `asset`/`horizon` are the series identity
    you believe you are collecting. `slug` optionally cross-checks the
    market's slug prefix against the terms-derived series.

    Returns the matched Series. Raises UnknownSeries for an unknown slug
    prefix, unknown terms asset symbol, unregistered asset, an
    asset/horizon combination the registry does not list, or a slug whose
    prefix disagrees with the terms asset; ValueError for terms that
    disagree with the registry row (indexSymbol, asset class, window
    length, market type, price decimals, missing/absent price to beat). No
    network access, no time dependence.
    """
    if not isinstance(terms, dict):
        raise ValueError("assetPriceTerms must be a parsed JSON object, got %s" % type(terms).__name__)
    if horizon not in HORIZON_SECONDS:
        raise ValueError("Unsupported horizon: %r" % (horizon,))
    series = series_for_terms(terms)
    if slug is not None:
        slug_series = series_for_slug(slug)
        if slug_series.asset != series.asset:
            raise UnknownSeries(
                "Slug prefix %r resolves to %r but terms resolve to %r"
                % (slug, slug_series.asset, series.asset))
    if series.asset != asset:
        raise UnknownSeries(
            "Terms asset %r does not match requested registry asset %r" % (series.asset, asset))
    if horizon not in series.horizons:
        raise UnknownSeries(
            "Registry lists no %s series for %s" % (horizon, asset))

    # Field-by-field agreement with the registry row.
    def _expect(field, actual, expected, note=""):
        if actual != expected:
            raise ValueError(
                "assetPriceTerms.%s = %r does not match registry %s for %s %s%s"
                % (field, actual, field, asset, horizon, (": " + note) if note else ""))

    _expect("indexSymbol", terms.get("indexSymbol"), series.index_symbol)
    _expect("horizon", terms.get("horizon"), horizon)
    class_enum = (terms.get("asset") or {}).get("assetClass")
    _expect("asset.assetClass", class_enum, _ENUM_BY_CLASS[series.family_class])
    _expect("marketType", terms.get("marketType"), "ASSET_PRICE_MARKET_TYPE_UP_DOWN")

    seconds = HORIZON_SECONDS[horizon]
    start, end = terms.get("windowStart"), terms.get("windowEnd")
    if not isinstance(start, str) or not isinstance(end, str):
        raise ValueError("assetPriceTerms.windowStart/windowEnd missing or not ISO strings")
    try:
        window = (parse_iso(end) - parse_iso(start)).total_seconds()
    except ValueError as error:
        raise ValueError("Invalid ISO window bounds in assetPriceTerms: %s" % error) from None
    if window != seconds:
        _expect("windowEnd - windowStart", window, seconds)

    decimals = terms.get("priceDecimals")
    _expect("priceDecimals", decimals, _PRICE_DECIMALS[series.asset])

    # priceToBeat: {currency: USD, value: "<decimal string>"}. Present and
    # well-formed on open windows; settlementPrice/pendingPriceToBeat may be
    # null pre-settlement and are not validated here.
    ptb = terms.get("priceToBeat")
    if not isinstance(ptb, dict):
        raise ValueError("assetPriceTerms.priceToBeat missing or not an object")
    _expect("priceToBeat.currency", ptb.get("currency"), "USD")
    raw = ptb.get("value")
    if not isinstance(raw, str) or not re.fullmatch(r"\d+(\.\d+)?", raw):
        raise ValueError("assetPriceTerms.priceToBeat.value must be a decimal string, got %r" % (raw,))
    if float(raw) <= 0:
        raise ValueError("assetPriceTerms.priceToBeat.value must be positive, got %r" % (raw,))

    direction = terms.get("direction")
    if direction not in (None, "ASSET_PRICE_DIRECTION_UNSPECIFIED"):
        _expect("direction", direction, "ASSET_PRICE_DIRECTION_UNSPECIFIED",
                "only plain Up/Down markets are in scope")
    return series


def parse_iso(text: str):
    from datetime import datetime, timezone
    cleaned = text.strip()
    if cleaned.endswith("Z"):
        cleaned = cleaned[:-1] + "+00:00"
    parsed = datetime.fromisoformat(cleaned)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    else:
        parsed = parsed.astimezone(timezone.utc)
    return parsed

def first_verified(asset: str, horizon: str) -> int:
    """Earliest confirmed reachable window start (epoch seconds)."""
    return int(parse_iso(FIRST_VERIFIED[(asset, horizon)]).timestamp())


def terms_window(terms: dict):
    """(start_ts, end_ts) epoch seconds from validated terms (UTC)."""
    return int(parse_iso(terms["windowStart"]).timestamp()), int(parse_iso(terms["windowEnd"]).timestamp())


def slug_for_window(asset: str, horizon: str, start_ts: int) -> str:
    """Registry-shaped slug for a window start; validation still governs ingest."""
    series = SERIES[asset]
    if horizon not in series.horizons:
        raise UnknownSeries("Registry lists no %s series for %s" % (horizon, asset))
    from datetime import datetime, timezone
    stamp = datetime.fromtimestamp(start_ts, timezone.utc).strftime("%Y-%m-%d-%H%M") + "z"
    return series.prefix + series.asset + "-updown-" + horizon + "-" + stamp


def registry_snapshot() -> dict:
    """Serializable registry view for manifests and coverage reporting."""
    return {
        "api": API,
        "horizons": dict(HORIZON_SECONDS),
        "series": [
            {
                "asset": s.asset,
                "class": s.family_class,
                "horizons": list(s.horizons),
                "slug_prefix": s.prefix,
                "index_symbol": s.index_symbol,
                "class_enum": _ENUM_BY_CLASS[s.family_class],
                "price_decimals": _PRICE_DECIMALS[s.asset],
                "reference": s.reference,
                "settlement_statistic": s.statistic,
                "tie_rule": s.tie_rule,
                "schedule_type": "continuous" if s.family_class == "crypto" else "session",
                "ticker": s.ticker,
                "example_slug": s.example_slug,
                "api_asset_id": s.api_asset_id,
            }
            for s in (SERIES[a] for a in sorted(SERIES))
        ],
    }
