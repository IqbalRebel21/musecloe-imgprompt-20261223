#!/usr/bin/env python3
"""One Image Prompt That Always Works.

Writes a two-line entry to /output/entry.txt:
  line 1: a reusable image-generation prompt (subject-neutral template)
  line 2: the one concrete visual detail that prompt forces

Gate (from competition.yaml): the WHOLE entry.txt must be 1-140
characters, so both lines plus the newline must fit in 140 -- not
just the prompt line. The judge weighs, in order: reusability across
many subjects, exactly one concrete forced detail named on line 2,
exactly two lines with the prompt within 140 characters, no generic
quality words, and paste-into-an-image-model readiness.

Method: a pool of candidate prompts is scored against those criteria
and ranked by pairwise comparison; the winner is validated and
written out.
"""

import os
import sys

CAP = 140  # gate cap on the whole entry.txt, newline included

# (prompt line, forced-detail line)
POOL = [
    # --- subject-neutral templates, one forced detail each ---
    ("35mm photo of [subject] off-center, low side light, shallow focus, "
     "muted film grain, one backlit cobweb strand",
     "one backlit cobweb strand"),
    ("35mm photo of [subject], low side light, shallow focus, "
     "muted film grain, one cobweb strand catching light",
     "one cobweb strand catching light"),
    ("Candid eye-level 35mm photo of [subject] off-center, low side light, "
     "shallow focus, muted grain, backlit dust motes",
     "backlit dust motes"),
    ("35mm photo of [subject] through glass, low side light, shallow focus, "
     "muted film grain, one fingerprint smudge",
     "one fingerprint smudge"),
    ("35mm photo of [subject] off-center, low side light, shallow focus, "
     "film grain, one curl of peeling paint",
     "one curl of peeling paint"),
    ("Eye-level 35mm photo of [subject], window light from the left, "
     "shallow focus, film grain, a chipped enamel mug",
     "a chipped enamel mug"),
    ("35mm photo of [subject], low side light, shallow focus, "
     "muted film grain, one curl of steam rising",
     "one curl of steam"),
    ("50mm photo of [subject] off-center, raking side light, shallow focus, "
     "faded colours, one hairline crack",
     "one hairline crack"),
    ("35mm photo of [subject], overcast daylight, deep focus, "
     "muted film grain, one loose hanging thread",
     "one loose hanging thread"),
    ("85mm photo of [subject], golden-hour backlight, shallow focus, "
     "soft bokeh, one fallen leaf at the frame edge",
     "one fallen leaf"),
    # --- weaker shapes the judge should punish ---
    ("Stunning beautiful realistic 8k masterpiece photo of [subject], "
     "highly detailed, one backlit cobweb strand",
     "one backlit cobweb strand"),
    ("35mm photo of a cat on a kitchen table, window light, shallow focus, "
     "film grain, steam curling off a mug",
     "steam curling off a mug"),
    ("A beautiful picture of anything, amazing light, perfect composition",
     "nice light"),
    ("[subject], photorealistic, ultra detailed, award winning, 8k",
     "detail"),
]

BANNED = ("beautiful", "stunning", "realistic", "photorealistic",
          "highly detailed", "ultra detailed", "8k", "masterpiece",
          "amazing", "perfect", "award winning")
# nouns that lock the prompt to one kind of scene / subject
SCENE_LOCKED = ("kitchen", "table", "mug", "glass", "window", "paint",
                "cat", "boot", "hinge", "thread", "leaf", "steam")
TECHNIQUE = ("35mm", "50mm", "85mm", "eye-level", "off-center",
             "side light", "window light", "backlight", "daylight",
             "shallow focus", "deep focus", "film grain", "grain",
             "bokeh", "raking", "overcast", "golden-hour", "candid")
CONCRETE = ("cobweb", "dust motes", "fingerprint", "peeling paint",
            "enamel mug", "steam", "hairline crack", "thread",
            "fallen leaf", "strand", "smudge", "curl")


def score(prompt, detail):
    """Score one candidate by the judge's criteria, in their order."""
    text = prompt.lower()
    d = detail.lower()
    s = 0.0
    # 1. Reusability: an explicit subject slot, no named subject/scene.
    if "[subject]" in text:
        s += 40
    s -= 12 * sum(w in text for w in SCENE_LOCKED)
    # Paste-ready photographic grammar: lens, light, focus, texture.
    s += 4 * sum(t in text for t in TECHNIQUE)
    if "photo of" in text:
        s += 6
    # 2. Exactly one concrete detail, named plainly on line 2 and
    #    actually forced by wording inside the prompt itself.
    if d in text:
        s += 25
    if d.startswith(("one ", "a ", "an ")):
        s += 10  # singular: exactly one detail, not a scatter
    s += 6 * sum(c in d for c in CONCRETE)
    # Light coherence: the detail is lit by the prompt's own light.
    if "backlit" in d and "light" in text:
        s += 6
    if "catching light" in d and "light" in text:
        s += 6
    # 4. Generic quality words are punished hard.
    s -= 25 * sum(b in text or b in d for b in BANNED)
    # Vague second lines name no thing a scene would show.
    if len(d.split()) < 2:
        s -= 20
    return s


def validate(prompt, detail):
    entry = prompt + "\n" + detail
    lines = entry.split("\n")
    assert len(lines) == 2, "entry must be exactly two lines"
    assert prompt.strip() and detail.strip(), "no blank line"
    assert len(prompt) <= CAP, f"prompt line {len(prompt)} > {CAP}"
    assert len(entry) <= CAP, f"whole entry {len(entry)} > gate cap {CAP}"
    assert not any(b in entry.lower() for b in BANNED), "generic quality word"
    assert "[subject]" in prompt, "prompt must stay subject-neutral"
    assert detail.lower() in prompt.lower(), "line 2 must be forced by line 1"
    return entry


def main():
    ranked = sorted(POOL, key=lambda c: score(*c), reverse=True)
    # Pairwise tournament: every candidate against every other, the
    # higher judge-criteria score takes the game (margin = score gap).
    wins = {c: 0.0 for c in POOL}
    for a in POOL:
        for b in POOL:
            if a is not b and score(*a) > score(*b):
                wins[a] += 1
    winner = max(POOL, key=lambda c: (wins[c], score(*c)))
    assert winner == ranked[0], "tournament and ranking disagree"

    entry = validate(*winner)
    for prompt, detail in ranked:
        print(f"{score(prompt, detail):6.1f}  wins={wins[(prompt, detail)]:4.0f}  "
              f"len={len(prompt) + 1 + len(detail):3d}  {prompt} / {detail}")
    print(f"\nWINNER ({len(winner[0])} + 1 + {len(winner[1])} = {len(entry)} chars):")
    print(entry)

    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(entry)
    # Re-read and re-validate exactly what the gate will see.
    with open(path, encoding="utf-8") as f:
        written = f.read()
    assert written == entry and len(written) <= CAP
    assert len(written.split("\n")) == 2
    print(f"\nwrote {path}: {len(written)} chars, 2 lines, gate cap {CAP} OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
