# Additional historical and recording routes

[GD review](README.md) · [Recorded feeds](RECORDINGS.md) · [Spot venues](VENUES.md)

**22 December 2026 · No additional source admitted.** These alternatives illustrate why book identity, historical capture and the strategy calendar must be established together.

## Euronext FX

The [2024 data suite](https://www.euronextfx.com/images/Euronext-FX-Data-Suite-2024.pdf) distinguishes historical ECN bid/offer data from daily flow measures. Level 1 describes one of four matching engines. The January 2016 history reference belongs to the daily flow product. Do not apply it to tick history. The [currency directory](https://fx-prod.euronextfx.com/index.php/trading-features/currency-pairs) did not establish dated availability of both pairs on one engine in the material reviewed.

The [venue rules](https://fx-prod.euronextfx.com/trading-features/features) describe incremental and snapshot formats, optional throttling and a Sunday 17:30 Eastern opening with daily maintenance. Require the exact historical subscriber settings, original receipt, loss evidence and firmness terms. A 17:30 session start conflicts with the current 17:00 New York daily/weekly grid for any dates where that schedule applies.

## Pico Raw Historical Data

[Pico's historical service](https://www.pico.net/products/market-services/market-data/historical-market-data/) describes native packets, hardware timestamping, redundant channels and recovery. It describes general coverage since 2016, varying by venue. Its [broader direct-feed business](https://www.pico.net/products/market-services/market-data/raw-market-data/) includes FX. These two statements do not establish that the historical archive includes a particular spot book.

Ask for an exact venue and channel inventory first. Feed-level delivery can include other symbols. Require an authorized scope and custodian-side separation before delivery or stop. Recovered packets must retain actual arrival order. First availability cannot be backdated to the missed broadcast. Even a 2016 start cannot supply a full pre-2018 study.

## Tardis and Kraken fiat spot

[Kraken lists EUR/USD and GBP/USD](https://www.kraken.com/ca/features/forex-trading-markets) among fiat markets. Its [announcement](https://blog.kraken.com/news/eur-gbp-usd-and-more-fx-trading-is-going-live-on-kraken) dates the FX launch to 2020. [Tardis's Kraken documentation](https://docs.tardis.dev/historical-data-details/kraken) describes venue coverage beginning June 2019 and UTC receive timestamps. Venue-level history can predate the instruments. The [collection notes](https://docs.tardis.dev/faq/data) distinguish recorder arrival from source time and address reconnects and missing messages.

This is a possible receipt mechanism for a separately authorized study. Exact historical fiat channels, joint ordering, uninterrupted coverage, trading week, contract and costs remain unverified. The launch dates exclude this route for the earlier horizon. Never substitute stablecoin crosses or perpetual contracts for the two spot pairs.
