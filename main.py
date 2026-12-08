#!/usr/bin/env python3
"""Write one sentence that would make a complete stranger smile.

The sentence is written to /output/entry.txt when that location is
writable, and to ./output/entry.txt as a local fallback otherwise.
"""

import re
from pathlib import Path

SENTENCE = (
    "Somewhere out there, a dog is dreaming about you specifically, "
    "and honestly, you are doing great in the dream."
)

MAX_LENGTH = 280
# Patterns that must never appear: links and wallet-like addresses.
FORBIDDEN = [
    re.compile(r"https?://", re.IGNORECASE),
    re.compile(r"www\.", re.IGNORECASE),
    re.compile(r"\b0x[0-9a-fA-F]{40}\b"),          # EVM address
    re.compile(r"\b[1-9A-HJ-NP-Za-km-z]{32,44}\b"),  # base58 wallet-like
]


def validate(sentence: str) -> None:
    """Raise ValueError unless the text is exactly one clean sentence."""
    text = sentence.strip()
    if not text:
        raise ValueError("sentence must not be empty")
    if "\n" in text:
        raise ValueError("sentence must be a single line")
    if len(text) > MAX_LENGTH:
        raise ValueError(f"sentence is {len(text)} chars, max is {MAX_LENGTH}")
    if text[-1] not in ".!?":
        raise ValueError("sentence must end with terminal punctuation")
    # Exactly one terminal punctuation mark, at the very end.
    if len(re.findall(r"[.!?]", text)) != 1:
        raise ValueError("text must contain exactly one sentence")
    for pattern in FORBIDDEN:
        if pattern.search(text):
            raise ValueError("sentence must not contain links or wallet addresses")


def write_entry(sentence: str) -> Path:
    """Write to /output/entry.txt, falling back to ./output/entry.txt."""
    for target in (Path("/output/entry.txt"), Path("./output/entry.txt")):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(sentence + "\n", encoding="utf-8")
            return target
        except OSError:
            continue
    raise OSError("could not write entry.txt to /output or ./output")


def main() -> None:
    validate(SENTENCE)
    path = write_entry(SENTENCE)
    # Round-trip check: what landed on disk must be exactly the sentence.
    written = path.read_text(encoding="utf-8").strip()
    if written != SENTENCE:
        raise OSError(f"verification failed: {path} does not match the sentence")
    validate(written)
    print(f"Wrote and verified {len(SENTENCE)}-character sentence at {path}:")
    print(SENTENCE)


if __name__ == "__main__":
    main()
