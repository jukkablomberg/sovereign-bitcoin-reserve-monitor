# Sovereign record — corrections log

The sovereign record (`data/sovereigns.json`) had no corrections route of its own, so its corrections are logged
here, newest first. The frozen monthly snapshots at [coinbucha.com/sovereign-bitcoin/snapshots](https://coinbucha.com/sovereign-bitcoin/snapshots) are never edited: a correction lands in the live
row and in the next monthly snapshot.

## 2026-12-25 — ten rows corrected, two states added, and no single total any more

- **What was wrong.** A check of all eleven rows against their sources found ten wrong or weak. The worst: Ukraine
  stood at 46,351 BTC "seized and held", China at 190,000. Nobody has shown that either state holds these coins. The
  live page added both to a total of 630,302 BTC, and the FAQ and the signal called that total "reserves".
- **Ukraine (UA)** 46,351 → no figure; `seized_held` → `no_position`. The number is the sum of what officials declared
  as their own for 2020 (Opendatabot, 7 April 2021). One withdrew 18,000 BTC of it on 9 April 2021 (ForkLog).
- **China (CN)** 190,000 → no figure; `seized_held` → `no_position`. About 195,000 BTC were seized in the PlusToken case
  (final judgment 26 November 2020). The judgment, as reported by Wu Blockchain, speaks of a sale and of money for the
  treasury. Arkham writes that it is unclear whether China still holds the coins.
- **United States (US)** 325,000 → 307,000; `strategic_reserve` → `seized_held`; date 2026-04-30 → 2026-12-15. The figure
  is Arkham's count of 15 December 2026. About 127,000 of the coins are still in court and about 95,000 are claimed back.
  The order of 6 March 2025 fills the reserve with finally forfeited coins; in July 2026 two departments still disagreed on who should run it.
- **United Kingdom (GB)** 61,000 stays; words and sources change. HMRC is struck: no source names it. The coins were
  seized by the Metropolitan Police; ownership is before the High Court (CPS annual report 2025-26; [2026] EWHC 2509 (KB)).
- **El Salvador (SV)** 7,861 → 7,874 (2026-12-23, the state's own 20 addresses). Added: the IMF says the coins added since
  June 2025 were private gifts.
- **Bhutan (BT)** 3,654 → 525 (Arkham, 15 December 2026). The old figure was Arkham's of 9 April 2026 and the linked article
  did not print it.
- **Finland (FI)** 90 stays, date 2026-05-15 → 2022-07-21: that is when Customs gave the count (Yle). The National Bureau of
  Investigation is struck: no source names it.
- **Germany (DE)** 0 → no figure. Saxony's prosecutors sold the 49,858 BTC, not the federal police. German police hold other
  seized coins: the federal government listed about 3,564 BTC secured in 2023 alone (Drucksache 20/12874).
- **Pakistan (PK)** 0 → no figure; announced 29 May 2025, not April 2026 (Dawn). The old link no longer opens.
- **Brazil (BR)** 0 → no figure; bill PL 4501/2024 filed 25 November 2024 and never withdrawn, so not "reintroduced in
  February 2026". The committee text aims for at least 1,000,000 BTC, not up to. Source: the Chamber's own record.
- **Czech Republic (CZ)** unchanged; one link that did not name the country is dropped.
- **Added.** Ireland (IE): 2,500 BTC seized in 2026 (Criminal Assets Bureau, 21 October 2026). Kazakhstan (KZ): a state crypto
  reserve of 700 million dollars, no amount of bitcoin published (National Bank of Kazakhstan).
- **After our figures.** Ireland: 500 BTC more left a wallet that the press links to the same case on 9 December 2026; the Bureau has not published
  it, so the row stays at 2,500. Ukraine: the state's asset agency sold seized crypto for the first time in December 2026 and named no coins.
- **Methodology.** (1) Coins a state owns and coins it seized are two sums and are never added up: 7,874 BTC owned as a
  reserve (one state), 370,590 BTC seized and held (four states). (2) `no_position` is shown as "No proven holding" and may
  carry a blank holding. (3) A source may be typed `context`: an official paper that supports the words but not the figure;
  it does not raise `source_quality`. (4) Share of supply is counted on the coins issued by that day, estimated from
  the date by the issue rule, not on a fixed 19,850,000. No status was added; the enum is unchanged.
- **The signal.** `sovereign_adoption` now carries `value` 7,874 (coins owned) and `extra.seized_btc` 370,590. The formula is
  unchanged. With five states and three plans it gives 78; it stood at 76. Without the two added states it would be 68. Past
  values are not rewritten.
- **Since when.** Ukraine, China, Bhutan, the United States, Germany, Finland, Pakistan and Brazil are wrong in every frozen
  snapshot: 2026-09-04 (DOI 10.5281/zenodo.23004345), 2026-10-01, 2026-11-01 and 2026-12-01. They stay as frozen. The
  snapshots page says so.
- **In `sovereign_diff`.** Comparing 2026-12-01 with the 2027-01-01 snapshot will show these rows as changed, two rows as
  added, and `total_held_btc` 630,180 → null with `owned_btc` and `seized_btc` new. These are corrections of the record, not
  coins that moved in December 2026. The answer carries `record_corrections` that says the same.
- **Events.** Six events replaced or dropped (Germany, the United States on 6 March 2025, Czech Republic on 31 December 2025,
  Brazil, Pakistan, Bhutan), nine added. See `data/events.json`.

## 2026-11-26 — new status `held_outside_reserves`; Czech Republic (CZ) takes it

- **Methodology.** One status added (methodology §3): `held_outside_reserves` — a primary source (the state or its
  central bank) says it holds bitcoin outside its official reserves; `holdings_btc` may be blank when no quantity is
  published. Label: "Held outside official reserves". It counts as held in the held totals, as `strategic_reserve`
  and `seized_held` do; a blank holding adds nothing to them (blank is not zero). No other status changed meaning.
- **The row.** CZ `status` `exploring` → `held_outside_reserves`, on the two ČNB releases of 13 November 2025 already
  cited ("The purchase was made outside its existing international reserves"). `status_history`: `exploring` ends
  2025-11-13; `held_outside_reserves` starts 2025-11-13. No other row changed.
- **Frozen snapshots** are not edited; they carry CZ as `exploring` and still validate (the enum only gained a value).
- **In `sovereign_diff`.** Comparing 2026-11-01 with the 2026-12-01 snapshot will also show CZ `status`
  `exploring` → `held_outside_reserves`. That is this correction of the record, not a change of Czech policy in
  November 2026.

## 2026-11-25 — Czech Republic (CZ): the ČNB holds bitcoin; the row said it held none

- **What was wrong.** The live row read `holdings_btc: 0`, `tier: 5`, framework "… No bill filed; no treasury
  position taken.", sourced to a secondary report only.
- **What the primary source says.** ČNB press release of 13 November 2025: "The Czech National Bank (CNB) has
  purchased digital assets for the first time in its history. The purchase was made outside its existing
  international reserves." The portfolio is a USD 1 million test portfolio of bitcoin, a USD stablecoin and a
  tokenised deposit, approved by the Bank Board on 30 October 2025, and "will not be actively increased". The
  release states no BTC quantity.
  English: https://www.cnb.cz/en/cnb-news/press-releases/The-CNB-creates-a-test-portfolio-of-digital-assets/ ·
  Czech: https://www.cnb.cz/cs/cnb-news/tiskove-zpravy/CNB-vytvorila-testovaci-portfolio-digitalnich-aktiv/
- **Since when.** The purchase was announced 13 November 2025. The row has been wrong in every frozen snapshot:
  2026-09-04 (DOI 10.5281/zenodo.23004345), 2026-10-01 and 2026-11-01 all carry CZ at 0 BTC. They stay as frozen.
- **The corrected row.** `holdings_btc: null` and `tier: null` (held, quantity not published: blank, never 0 and
  never an estimate from the dollar figure); framework rewritten from the release; `as_of: 2025-11-13`; the two
  ČNB releases cited as primary sources.
- **Not corrected.** `status` stays `exploring`: no value in the status enum means "held, outside reserves"
  (`seized_held` is for seizures; `strategic_reserve` and `announced_not_yet_held` do not fit). A new status is a
  methodology change and was not made in this correction.
- **In `sovereign_diff`.** Comparing 2026-11-01 with the 2026-12-01 snapshot will show CZ `holdings_btc` 0 → null,
  `tier` 5 → null and a new framework, `as_of` and source set. That is this correction of the record, not a
  purchase in November 2026.
