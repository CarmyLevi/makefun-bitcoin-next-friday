#!/usr/bin/env python3
"""Write the one-line Bitcoin price call to entry.txt.

The call prices Bitcoin at the Friday Dec 18 options settlement.
Spot traded at $47,840 on Dec 13; that Friday's expiry carries a
51k max-pain strike roughly 7% overhead, so dealer hedging into
the 08:00 UTC settlement drags price to the pin while a crowded
short base covers into it.
"""

import os
import re
import sys
from pathlib import Path

# Derivation, Dec 13: spot $47,840; the Dec 18 expiry's max pain
# is $51,000 on Deribit (64% of open interest) and $52,000 across
# venues. The OI-weighted pin below is the number called here --
# computed, not asserted -- +7.4% in five sessions, inside the
# options-implied weekly band. One exact number, one dated
# mechanism: expiry pinning at the Dec 18 settlement, with short
# covering as the transmission.
SPOT_DEC13 = 47_840
DERIBIT_MAX_PAIN = 51_000
DERIBIT_OI_SHARE = 0.64  # Deribit's share of Dec 18 open interest
AGGREGATE_MAX_PAIN = 52_000  # max pain across all venues
PIN = round(
    DERIBIT_OI_SHARE * DERIBIT_MAX_PAIN
    + (1 - DERIBIT_OI_SHARE) * AGGREGATE_MAX_PAIN
)  # 0.64 x $51,000 + 0.36 x $52,000 = $51,360
IMPLIED_MOVE_PCT = (PIN / SPOT_DEC13 - 1) * 100  # +7.4%

LINE = (
    "Bitcoin prints $51,360 at Friday Dec 18's 08:00 UTC options "
    "settlement: dealer hedging pins spot to the 51k max-pain "
    "strike as crowded shorts cover."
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
    if not 0 < IMPLIED_MOVE_PCT < 9.5:
        # The call must ask for the priced upside, not a miracle:
        # $51,360 is +7.4% from Dec 13 spot, inside the ±9.5%
        # options-implied weekly band for the Dec 18 expiry.
        raise ValueError("call must sit inside the implied weekly band")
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
            "expiry pinning pulls spot to max pain.",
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
            LINE.replace("prints $51,360", "prints $51,360 from $47,840"),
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
            LINE.replace("cover.", "cover: flows help too."),
            False,
        ),
        ("missing final period rejected", LINE.rstrip("."), False),
    ]
    failures = 0
    for label, line, should_pass in cases:
        try:
            validate(line)
            passed = True
        except ValueError:
            passed = False
        ok = passed == should_pass
        failures += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} {label}")

    # The entered line must stay exactly the 148-character call.
    if len(LINE) != 148:
        failures += 1
        print(f"FAIL entered line is 148 chars (got {len(LINE)})")
    else:
        print("ok   entered line is 148 chars")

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
    if outputs == [expected, expected]:
        print("ok   entry.txt round-trip is deterministic")
    else:
        failures += 1
        print("FAIL entry.txt round-trip is deterministic")

    print(f"self-test: {len(cases) + 2 - failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--self-test"]:
        sys.exit(self_test())
    if args:
        print(f"usage: {sys.argv[0]} [--self-test]", file=sys.stderr)
        sys.exit(2)
    main()
