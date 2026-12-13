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
from pathlib import Path

# Derivation, Dec 13: spot $47,840; the Dec 18 expiry's max pain
# is $51,000 on Deribit (64% of open interest) and $52,000 across
# venues, an OI-weighted pin of $51,360 -- the number called here,
# +7.4% in five sessions, inside the options-implied weekly band.
# One exact number, one dated mechanism: expiry pinning at the
# Dec 18 settlement, with short covering as the transmission.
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
    if prices != ["$51,360"]:
        raise ValueError(f"line must carry one exact price, got {prices}")
    hedges = ("maybe", "could", "might", "possibly", "perhaps")
    if any(word in line.lower() for word in hedges):
        raise ValueError("line must commit to its number, not hedge")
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


if __name__ == "__main__":
    main()
