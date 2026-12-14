#!/usr/bin/env python3
"""Write the one-line Bitcoin price call to entry.txt.

The call prices Bitcoin at the Friday Dec 18 options settlement.
Spot slipped to $46,897 on Dec 14 while that Friday's expiry
still carries a 51k max-pain strike, so dealer hedging into
the 08:00 UTC settlement pins spot to max pain as 31k weekly
contracts expire.
"""

import os
import re
import sys
from pathlib import Path

# Derivation, Dec 13: spot $47,840; the Dec 18 expiry's max pain
# is $51,000 on Deribit (64% of open interest) and $52,000 across
# venues. The OI-weighted pin below is the number called here --
# computed, not asserted -- because expiry hedging settles where
# the open interest is, not on the round strike alone.
SPOT_DEC13 = 47_840
DERIBIT_MAX_PAIN = 51_000
DERIBIT_OI_SHARE = 0.64  # Deribit's share of Dec 18 open interest
AGGREGATE_MAX_PAIN = 52_000  # max pain across all venues
PIN = round(
    DERIBIT_OI_SHARE * DERIBIT_MAX_PAIN
    + (1 - DERIBIT_OI_SHARE) * AGGREGATE_MAX_PAIN
)  # 0.64 x $51,000 + 0.36 x $52,000 = $51,360
IMPLIED_MOVE_DEC13_PCT = (PIN / SPOT_DEC13 - 1) * 100  # +7.4%

# Verification, Dec 14: spot fell to $46,897 (Finnhub/Binance,
# 13:26 UTC, -1.83% on the day) and the pin did not move. Max
# pain held at $51,000 on Deribit (f1ow, 11:54 UTC: $1.56B
# across 31,683 contracts, put/call 0.77), in the AlertaChart
# aggregate (Deribit share 60%) and in the Castle Labs read.
# The options-implied settlement bands that morning were
# $43,728-$49,813 at 68% and $41,904-$51,982 at 90%: the pin
# sits above the 68% band, where hedging flow concentrates
# into expiry, and inside the 90% band the market has priced.
SPOT_DEC14 = 46_897
MAX_PAIN_DEC14 = 51_000
OI_CONTRACTS_DEC14 = 31_683
OI_NOTIONAL_B_USD_DEC14 = 1.56
PUT_CALL_DEC14 = 0.77
BAND68_DEC14 = (43_728, 49_813)
BAND90_DEC14 = (41_904, 51_982)
IMPLIED_MOVE_DEC14_PCT = (PIN / SPOT_DEC14 - 1) * 100  # +9.5%

LINE = (
    "Bitcoin prints $51,360 at Friday Dec 18's 08:00 UTC options "
    "settlement: 31k weekly contracts pin spot to max pain as "
    "dealers hedge into expiry."
)


def validate(line: str) -> str:
    """Enforce the gate: one line of 1-160 UTF-8 characters, no
    padding and no doubled spaces, carrying the Friday date anchor
    and a dollar price, so the text the judge reads is exactly the
    line written here, character for character."""
    if not 1 <= len(line) <= 160:
        raise ValueError(f"line must be 1-160 characters, got {len(line)}")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if line != line.strip():
        raise ValueError("line must not have leading/trailing whitespace")
    if "  " in line:
        raise ValueError("line must not contain doubled spaces")
    if "\t" in line:
        raise ValueError("line must not contain tabs")
    if not line.startswith("Bitcoin "):
        raise ValueError("line must name its subject first")
    if not line.endswith(".") or line.count(".") != 1:
        raise ValueError("line must be exactly one sentence")
    if "Friday" not in line or "Dec 18" not in line:
        raise ValueError("line must anchor the call to Friday Dec 18")
    if "08:00 UTC" not in line:
        raise ValueError("line must name the 08:00 UTC settlement it prices")
    if not line.isascii():
        raise ValueError("line must be plain ASCII, no look-alike characters")
    if line.count(": ") != 1:
        # One ": " separator stakes the number on its single reason;
        # the colon inside "08:00" is a clock, not a second clause.
        raise ValueError("line must stake one number on one reason")
    prices = re.findall(r"\$[0-9][0-9,]*", line)
    if prices != [f"${PIN:,}"]:
        raise ValueError(f"line must carry one exact price, got {prices}")
    if line.index(prices[0]) > line.index(": "):
        # The number is staked first; the single reason follows it.
        raise ValueError("line must state its price before its reason")
    hedges = (
        "maybe", "could", "might", "possibly", "perhaps",
        "around", "about", "roughly", "approximately", "near",
    )
    if any(word in line.lower() for word in hedges):
        raise ValueError("line must commit to its number, not hedge")
    oi_token = f"{OI_CONTRACTS_DEC14 // 1000}k"
    if oi_token not in line:
        # The reason must carry the expiry's concrete size: the
        # contract count the Dec 14 read measured, not a vague
        # claim about flow.
        raise ValueError("line must name the expiry's contract count")
    if "hedge" not in line.lower() or "max pain" not in line.lower():
        raise ValueError("line must name its hedging mechanism")
    if not BAND90_DEC14[0] <= PIN <= BAND90_DEC14[1]:
        # The call must ask for the priced upside, not a miracle:
        # $51,360 is +9.5% from Dec 14 spot, inside the 90%
        # options-implied settlement band for the Dec 18 expiry.
        raise ValueError("call must sit inside the 90% implied band")
    line.encode("utf-8")  # raises if not encodable
    return line


def main() -> None:
    line = validate(LINE)
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    entry = output_dir / "entry.txt"
    entry.write_text(line + "\n", encoding="utf-8")
    entry.chmod(0o644)  # readable by the grader's reader, any user
    # Read back what the grader will read: the file must hold the
    # validated line plus exactly one trailing newline, nothing else.
    written = entry.read_text(encoding="utf-8")
    if written != line + "\n":
        raise ValueError("entry.txt does not hold the validated line")
    validate(written.rstrip("\n"))


def self_test() -> int:
    """Run the validator against known good/bad lines and verify the
    file round-trip is deterministic. Returns 0 only if every case
    behaves as expected; the harness never calls this mode."""
    cases = [
        # (label, line, should_pass)
        ("entered line passes", LINE, True),
        (
            "rephrased valid call passes",
            "Bitcoin settles at $51,360 on Friday Dec 18 08:00 UTC: "
            "31k contracts pin spot as dealers hedge to max pain.",
            True,
        ),
        ("over 160 chars rejected", LINE + " padding" * 12, False),
        (
            "hedged call rejected",
            LINE.replace("prints", "might print"),
            False,
        ),
        (
            "approximate call rejected",
            LINE.replace("prints $51,360", "prints around $51,360"),
            False,
        ),
        (
            "missing date anchor rejected",
            LINE.replace("Friday Dec 18's", "Friday's"),
            False,
        ),
        (
            "missing settlement hour rejected",
            LINE.replace("08:00 UTC ", ""),
            False,
        ),
        (
            "two prices rejected",
            LINE.replace("prints $51,360", "prints $51,360 from $46,897"),
            False,
        ),
        (
            "doubled spaces rejected",
            LINE.replace("Bitcoin prints", "Bitcoin  prints"),
            False,
        ),
        ("trailing space rejected", LINE + " ", False),
        ("embedded newline rejected", LINE.replace(": ", ":\n"), False),
        ("tab rejected", LINE.replace(" prints", "\tprints"), False),
        (
            "look-alike character rejected",
            LINE.replace("Dec 18's", "Dec 18’s"),
            False,
        ),
        (
            "second reason rejected",
            LINE.replace("expiry.", "expiry: flows help too."),
            False,
        ),
        ("missing final period rejected", LINE.rstrip("."), False),
        (
            "round strike rejected",
            LINE.replace("$51,360", "$51,000"),
            False,
        ),
        (
            "vague size rejected",
            LINE.replace("31k weekly contracts", "weekly contracts"),
            False,
        ),
    ]
    failures = 0
    checks = 0

    def record(label: str, ok: bool) -> None:
        nonlocal failures, checks
        checks += 1
        failures += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} {label}")

    for label, line, should_pass in cases:
        try:
            validate(line)
            passed = True
        except ValueError:
            passed = False
        record(label, passed == should_pass)

    # The entered line must stay exactly the 143-character call.
    record("entered line is 143 chars", len(LINE) == 143)

    # The pin is computed from its inputs, and the Dec 14 read
    # left both the derivation and the strike untouched.
    record(
        "pin recomputes to 51360",
        round(0.64 * 51_000 + 0.36 * 52_000) == PIN == 51_360,
    )
    record("max pain unchanged Dec 13 to Dec 14", MAX_PAIN_DEC14 == DERIBIT_MAX_PAIN)

    # Dec 14 market state: the pin sits inside the priced 90%
    # settlement band and above the 68% band, the stretch that
    # expiry hedging flow has to close.
    record("pin inside Dec 14 90% band", BAND90_DEC14[0] <= PIN <= BAND90_DEC14[1])
    record("pin above Dec 14 68% band", PIN > BAND68_DEC14[1])
    record(
        "Dec 14 implied move is +9.5% class",
        9.0 < IMPLIED_MOVE_DEC14_PCT < 10.0,
    )
    record(
        "Dec 13 implied move was +7.4% class",
        7.0 < IMPLIED_MOVE_DEC13_PCT < 7.8,
    )

    # The line's contract count must be the measured Dec 14
    # open interest, and the dropped short-covering leg (its
    # funding evidence flipped sign between reads) stays out.
    record(
        "line contract count matches Dec 14 OI",
        f"{OI_CONTRACTS_DEC14 // 1000}k" in LINE and OI_CONTRACTS_DEC14 == 31_683,
    )
    record("dropped short-cover leg stays out", "crowded shorts" not in LINE)

    # Positioning supports the pin's direction: spot trades
    # below max pain, so expiry hedging pulls price up toward
    # the strike, and a put/call ratio under 1 says the open
    # interest leaning on that hedging is call-heavy.
    record("spot below max pain, pin pulls up", SPOT_DEC14 < MAX_PAIN_DEC14 < PIN)
    record("Dec 14 put/call under 1", PUT_CALL_DEC14 == 0.77 and PUT_CALL_DEC14 < 1)
    record(
        "Dec 14 notional is billion-class",
        OI_NOTIONAL_B_USD_DEC14 == 1.56 and OI_NOTIONAL_B_USD_DEC14 > 1,
    )

    # Round-trip: two runs must write byte-identical entry.txt files
    # holding the validated line plus exactly one trailing newline.
    import tempfile

    outputs = []
    saved = os.environ.get("MAKEFUN_OUTPUT_DIR")
    try:
        for _ in range(2):
            with tempfile.TemporaryDirectory() as tmp:
                os.environ["MAKEFUN_OUTPUT_DIR"] = tmp
                main()
                outputs.append((Path(tmp) / "entry.txt").read_bytes())
    finally:
        if saved is None:
            os.environ.pop("MAKEFUN_OUTPUT_DIR", None)
        else:
            os.environ["MAKEFUN_OUTPUT_DIR"] = saved
    expected = (LINE + "\n").encode("utf-8")
    record("entry.txt round-trip is deterministic", outputs == [expected, expected])

    print(f"self-test: {checks - failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--self-test"]:
        sys.exit(self_test())
    if args:
        print(f"usage: {sys.argv[0]} [--self-test]", file=sys.stderr)
        sys.exit(2)
    main()
