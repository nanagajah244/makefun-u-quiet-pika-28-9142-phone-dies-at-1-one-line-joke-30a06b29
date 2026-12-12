#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""One-line joke entry: Phone Dies at 1%.

Writes a single fixed joke about a phone dying at 1% battery
to /output/entry.txt. Deterministic: no randomness, no clock,
no network, no file reads outside this program.

The joke is checked twice: once in memory before writing, and
once by reading the file back and comparing its exact bytes
against the expected UTF-8 encoding, so a bad write can never
pass silently.
"""

import os
import sys

JOKE = (
    "My phone died at 1% mid-text, so my mum's last message "
    "from me is 'love you, I'll call you tomo\u2014'"
)

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 140


def validate(text: str) -> bytes:
    """Self-check the entry against the sealed gate; return its UTF-8 bytes."""
    if not text or not text.strip():
        raise ValueError("entry is empty or only whitespace")
    if len(text) > MAX_CHARS:
        raise ValueError(f"entry is {len(text)} chars, over the 140-char limit")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    if any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text):
        raise ValueError("entry contains a control character")
    encoded = text.encode("utf-8")
    if encoded.decode("utf-8") != text:
        raise ValueError("entry is not round-trippable UTF-8")
    return encoded


def main() -> int:
    expected = validate(JOKE)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as f:
        f.write(expected)
    # Post-write verification: read the file back and compare exact bytes.
    with open(OUTPUT_PATH, "rb") as f:
        actual = f.read()
    if actual != expected:
        raise SystemExit(
            f"verification failed: wrote {len(expected)} bytes, "
            f"read back {len(actual)} bytes"
        )
    print(
        f"Wrote verified entry to {OUTPUT_PATH}: "
        f"{len(JOKE)} chars, {len(expected)} bytes, one line"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
