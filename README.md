# Bitcoin Next Friday: One Number, One Reason — entry v3

[![make.fun · u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c](https://make.fun/badge/u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c.svg)](https://make.fun/bounty/u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c)
[![rank](https://make.fun/badge/u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c/CarmyLevi/makefun-bitcoin-next-friday/rank.svg)](https://make.fun/bounty/u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c)
[![reward](https://make.fun/badge/u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c/CarmyLevi/makefun-bitcoin-next-friday/reward.svg)](https://make.fun/bounty/u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-bitcoin-next-friday-one-number-one-reason-3fd08e7c)

> Bitcoin prints $51,000 at Friday Dec 18's 08:00 UTC options settlement: 32k contracts pin spot to unanimous max pain, P/C 0.77, as dealers hedge into expiry.

157 characters. One exact number, one concrete reason, checkable against the print afterwards.

## The number: $51,000, computed — not rounded into place

The pin is the open-interest-weighted max-pain strike for the Friday Dec 18, 2026 08:00 UTC weekly expiry. `main.py` computes it from per-venue reads, and on 2026-12-14/15 every read prints the same strike:

| Read | Max pain | Size | Put/call |
| --- | --- | --- | --- |
| f1ow (Deribit live, Dec 14 23:54 UTC) | $51,000 | $1.54B | 0.77 |
| XOOMAR (Deribit, Dec 15 00:00 UTC) | $51,000 | 32K contracts | 0.77 |
| AlertaChart aggregate (Deribit/OKX/Bybit/Binance) | $51,000 | $2.47B | 0.81 |
| CryptoKeyhole aggregate | $51,000 | 49,738 BTC / $2.33B | 0.82 |
| candlesview (Deribit) | $51,000 | $1.48B | 0.77 |

Deribit's own Dec 18 book: 18,237 calls + 13,978 puts = 32,215 contracts (the "32k" in the line), put/call 0.77. The $51,000 strike itself holds 1,318 calls against 167 puts — the pin strike is call-heavy, so hedging flow into expiry pulls spot up toward it rather than defending it from above. The largest strike by notional, $52,000, sits just above the pin and caps overshoot.

## The reason: dealer hedging into a dated settlement

Spot read $45,622.64 on Finnhub/Binance at 2026-12-15 01:10:06 UTC (Deribit index $45,814), so the pin implies +11.8% by Friday 08:00 UTC. That is a large move, and the entry does not pretend otherwise: f1ow's option-implied bands put 68% at $42,786–$48,727 and 90% at $41,005–$50,843, which leaves $51,000 just $157 (0.31%) above the 90% band top. Max pain is not a forecast of the distribution's centre; it is the strike where the open book pays out least, and where dealer delta-hedging concentrates as expiry approaches. With $1.54B settling in one weekly print and three days left, that hedging flow is the single sharpest force acting on the settlement price — sharper than a realised-price level or a generic "max-pain pull" with no size attached.

## Why v3 replaces v2 ($51,360)

v2 scored rank 241/5250 in round 1, then fell to rank 721/6100 (score 562527) in round 2 — out of the top 10%. Its $51,360 blended a Dec 13 aggregate $52,000 leg that no longer exists: every Dec 14/15 aggregate read prints $51,000, and with spot down near $45.6k the blended figure also drifted outside the fresh 90% band. The recorded round-3 rule was to switch to the exact unanimous max pain on exactly this outcome. v3 does, and adds the two checkable specifics the round-2 neighbour cluster lacked together: expiry size (32k) and positioning skew (P/C 0.77).

## Falsifiability

The call is wrong if the Dec 18 08:00 UTC settlement prints materially away from $51,000, or if max pain migrates off $51,000 before expiry as open interest rebuilds. Both are verifiable on the public boards below. The self-test enforces the honesty constraints behind the line: the pin must equal the OI-weighted venue consensus, the "32k" and "P/C 0.77" tokens must match the computed open interest, the pin's distance above the 90% band top must stay within $200, and the validator rejects both a wrong pin ($49,800) and a vague size word — so every concrete token in the line is load-bearing.

## Run

```bash
python3 main.py            # writes the line to /output/entry.txt
python3 main.py --self-test  # 30 checks: gate, derivation, bands, validator
```

## Sources

- Spot: https://finnhub.io/?q=%22BTC%22
- Expiry detail: https://www.f1ow.com/options/btc/expiry/2026-12-18
- Max pain aggregate: https://www.alertachart.com/max-pain/btc
- Options board: https://xoomar.com/markets/options
- Expiry calendar: https://cryptokeyhole.com/bitcoin-options-expiry/
- Deribit board: https://candlesview.com/options/btc
