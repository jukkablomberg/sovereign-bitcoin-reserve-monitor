#!/usr/bin/env python3
"""
Sovereign Bitcoin Reserve Monitor — daily refresh script.

Responsibility:
    1. Fetch current BTC/USD and BTC/EUR price from CoinGecko (free public endpoint).
    2. Re-read data/sovereigns.json (hand-curated holdings — do NOT auto-scrape).
    3. Recompute tier, source_quality, derived USD/EUR values, and percent-of-supply.
    4. Stamp a new generated_at timestamp.
    5. Write data/sovereigns.json back atomically.

Run locally:
    python3 scripts/update.py

Run in CI:
    See .github/workflows/update.yml (scheduled daily 02:00 UTC).

Methodology: see methodology.md §6. This script automates ONLY computed fields.
All holdings_btc figures must be edited by hand against primary sources.
"""

import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = REPO_ROOT / "data" / "sovereigns.json"
METHODOLOGY_VERSION = "v0.1.0"

COINGECKO_URL = (
    "https://api.coingecko.com/api/v3/simple/price"
    "?ids=bitcoin&vs_currencies=usd,eur"
)

# [CB-SOVEREIGN-RECORD-CORRECTION] 2026-12-25: coins issued up to a block height, by the issue rule (50 BTC a block, halved every
# 210,000 blocks). It replaces the fixed 19,850,000, which was about 280,000 too low in December 2026.
NETWORK_FILE = REPO_ROOT / "data" / "network.json"
DEFAULT_TOTAL_SUPPLY = 20_129_415  # height 981,412, 24 December 2026; used only when no height can be read


def issued_supply(height: int) -> int:
    blocks, reward, total = height + 1, 50 * 10**8, 0
    while blocks > 0 and reward > 0:
        n = min(blocks, 210_000)
        total += n * reward
        blocks -= n
        reward //= 2
    return total // 10**8


def current_supply(fallback) -> int:
    """From the newest height scan_network.py wrote; the file's own last figure when there is none."""
    try:
        height = json.loads(NETWORK_FILE.read_text(encoding="utf-8")).get("difficulty_height")
        if isinstance(height, int) and height > 900_000:
            return issued_supply(height)
    except (OSError, ValueError):
        pass
    return int(fallback or DEFAULT_TOTAL_SUPPLY)


def fetch_btc_price() -> tuple[float, float]:
    """Return (usd, eur) BTC price from CoinGecko. Falls back to last known values on failure."""
    try:
        req = urllib.request.Request(
            COINGECKO_URL,
            headers={"User-Agent": "sovereign-btc-monitor/0.1 (+https://github.com/jukkablomberg/sovereign-bitcoin-reserve-monitor)"},
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read())
        usd = float(payload["bitcoin"]["usd"])
        eur = float(payload["bitcoin"]["eur"])
        return usd, eur
    except Exception as exc:  # noqa: BLE001
        print(f"[warn] CoinGecko fetch failed ({exc}); using last-known prices from file.", file=sys.stderr)
        return None, None


def compute_source_quality(sources) -> str:
    """Grade a row's provenance from its OWN citations (C-SOV-PROVENANCE).

    "primary" iff at least one cited source is type "primary", else "secondary".
    No sources, or sources of unknown type, grade "secondary" — absence of
    evidence is never evidence of primacy.

    This mirrors `sourceQuality()` in src/lib/entities.ts exactly; the field is
    computed, never hand-authored, so it cannot drift from the sources array.
    Do NOT "upgrade" a row by re-sourcing a holding from an aggregator: §6 puts
    verification above recency, and a secondary reading dressed as primary is
    the defect this field exists to remove.
    """
    return "primary" if any((s or {}).get("type") == "primary" for s in (sources or [])) else "secondary"


def compute_tier(holdings_btc: int) -> int:
    if holdings_btc >= 100_000:
        return 1
    if holdings_btc >= 5_000:
        return 2
    if holdings_btc >= 100:
        return 3
    if holdings_btc >= 1:
        return 4
    return 5


def main() -> int:
    if not DATA_FILE.exists():
        print(f"[error] {DATA_FILE} not found", file=sys.stderr)
        return 1

    with DATA_FILE.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    usd, eur = fetch_btc_price()
    if usd is None:
        usd = float(data.get("meta", {}).get("btc_price_usd") or 0)
        eur = float(data.get("meta", {}).get("btc_price_eur") or 0)
        if usd == 0:
            print("[error] no fallback prices in existing data; aborting.", file=sys.stderr)
            return 2

    data["meta"]["btc_price_usd"] = round(usd, 2)
    data["meta"]["btc_price_eur"] = round(eur, 2)
    data["meta"]["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    data["meta"]["methodology_version"] = METHODOLOGY_VERSION
    data["meta"]["total_btc_supply"] = current_supply(data["meta"].get("total_btc_supply"))

    total_supply = float(data["meta"]["total_btc_supply"])
    for entry in data["sovereigns"]:
        # [C-SOVEREIGN-CZ-ROW] 2026-11-25: a null holding is "held, quantity not published" (the
        # source states a holding but no BTC figure) — blank is not zero. Its tier and derived
        # values stay null too; a 0 or an estimate from a dollar figure would be invented.
        if entry.get("holdings_btc") is None:
            entry["holdings_btc"] = None
            entry["tier"] = None
            entry["source_quality"] = compute_source_quality(entry.get("sources"))
            entry.pop("_derived", None)
            entry["_derived"] = {"usd_value": None, "eur_value": None, "pct_of_supply": None}
            continue
        holdings = int(entry["holdings_btc"])
        entry["tier"] = compute_tier(holdings)
        # Provenance grade, derived from this row's sources[]. Recomputed every
        # refresh so a hand edit to the field cannot survive.
        entry["source_quality"] = compute_source_quality(entry.get("sources"))
        # Derived (read-only) fields for the dashboard. Computed at every refresh.
        derived = {
            "usd_value": round(holdings * usd, 2),
            "eur_value": round(holdings * eur, 2),
            "pct_of_supply": round(100 * holdings / total_supply, 4) if total_supply else 0,
        }
        # Re-seat `_derived` as the last key so the computed block stays at the
        # foot of every row and the new field lands above it, not after it.
        entry.pop("_derived", None)
        entry["_derived"] = derived

    tmp_path = DATA_FILE.with_suffix(".json.tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp_path, DATA_FILE)

    n = len(data["sovereigns"])
    owned = sum(int(s["holdings_btc"]) for s in data["sovereigns"] if s.get("holdings_btc") and s["status"] in ("strategic_reserve", "held_outside_reserves"))
    seized = sum(int(s["holdings_btc"]) for s in data["sovereigns"] if s.get("holdings_btc") and s["status"] == "seized_held")
    print(
        f"[ok] wrote {DATA_FILE.relative_to(REPO_ROOT)} — "
        f"{n} sovereigns, {owned:,} BTC owned, {seized:,} BTC seized and held, BTC/USD {usd:,.0f}, BTC/EUR {eur:,.0f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
