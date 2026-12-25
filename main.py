#!/usr/bin/env python3
"""One Image Prompt That Always Works (final iteration).

Writes a two-line entry to entry.txt:
  line 1: a reusable image-generation prompt (subject-neutral)
  line 2: the one concrete visual detail that prompt forces

Gate: the WHOLE entry.txt must be 1-140 characters, both lines plus
the newline included -- not just the prompt line.

The prompt is photographic grammar that survives swapping the
subject: a 50mm lens (no wide-angle distortion), eye-level
viewpoint, off-center framing, a plain backdrop (the background
portraits, pets, products and interiors already share), low sun
from a named side, and shallow focus. The one forced detail is a
long diagonal shadow: large enough for a model to render, ordinary
enough to belong in almost any real scene, and produced by the
prompt's own low side light, so it never competes with the
subject. No generic quality words anywhere.

Validated (exactly two lines, whole entry within the cap, detail
forced by line 1, no banned words) and written to entry.txt in
$MAKEFUN_OUTPUT_DIR (falling back to /output).
"""

import os

CAP = 140  # gate cap on the whole entry.txt, newline included

PROMPT = ("50mm eye-level photo, [subject] off-center, plain "
          "backdrop, low sun left, shallow focus, one long diagonal "
          "shadow")
DETAIL = "one long diagonal shadow"

BANNED = ("beautiful", "stunning", "realistic", "photorealistic",
          "highly detailed", "8k", "masterpiece")


def validate(prompt, detail):
    entry = prompt + "\n" + detail
    assert len(entry.split("\n")) == 2, "entry must be exactly two lines"
    assert prompt.strip() and detail.strip(), "no blank line"
    assert 1 <= len(entry) <= CAP, (
        f"whole entry {len(entry)} chars, gate cap {CAP}")
    assert "[subject]" in prompt, "prompt must stay subject-neutral"
    assert detail.lower() in prompt.lower(), (
        "line 2 detail must be forced by line 1")
    low = entry.lower()
    assert not any(b in low for b in BANNED), "generic quality word"
    return entry


def main():
    entry = validate(PROMPT, DETAIL)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(entry)
    os.chmod(path, 0o644)
    print(entry)
    print(f"-> {path}: {len(entry)} chars, 2 lines, gate cap {CAP} OK")


if __name__ == "__main__":
    main()
