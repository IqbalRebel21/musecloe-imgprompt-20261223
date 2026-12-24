#!/usr/bin/env python3
"""One Image Prompt That Always Works (round-2 rewrite).

Writes a two-line entry to /output/entry.txt:
  line 1: a reusable image-generation prompt (subject-neutral template)
  line 2: the one concrete visual detail that prompt forces

Gate: the WHOLE entry.txt must be 1-140 characters, both lines plus
the newline included -- not just the prompt line.

Round 1 forced "one backlit cobweb strand": a detail that is creepy,
easy for an image model to drop, and hard to believe next to many
subjects (a product shot, a portrait, a meal). This version forces a
detail that is large enough to render, ordinary enough to belong in
almost any real scene, and lit by the prompt's own light:

    50mm eye-level photo of [subject] off-center, plain wall,
    warm left window light, shallow focus, cracked plaster patch
    cracked plaster patch

Why it survives swapping the subject: everything except the slot is
photographic grammar -- a 50mm lens (no wide-angle distortion),
eye-level viewpoint, off-center framing, a plain wall (the backdrop
portraits, pets, products, interiors and street scenes already
share), warm window light from a named side, and shallow focus. The one
forced detail sits on that wall, so it never competes with the
subject, and the raking window light is exactly what makes cracked
plaster visible. No generic quality words anywhere.

Candidates are scored against the judge's criteria in order
(reusability, one concrete forced detail, two lines within the cap,
no generic quality words, paste-ready specificity) and ranked by
pairwise comparison; the winner is validated and written out.
"""

import os
import sys

CAP = 140  # gate cap on the whole entry.txt, newline included

# (prompt line, forced-detail line)
POOL = [
    # --- subject-neutral templates, one forced detail each ---
    ("50mm eye-level photo of [subject] off-center, plain wall, "
     "warm left window light, shallow focus, cracked plaster patch",
     "cracked plaster patch"),
    ("50mm eye-level photo of [subject] off-center, plain wall, "
     "left window light, shallow focus, cracked plaster patch",
     "cracked plaster patch"),
    ("50mm photo of [subject] off-center, plain wall, soft left "
     "window light, shallow focus, one cracked plaster patch",
     "one cracked plaster patch"),
    ("50mm photo of [subject] off-center beside a doorway, soft "
     "side light, shallow focus, one rust-flecked hinge",
     "one rust-flecked hinge"),
    ("50mm photo of [subject] off-center, plain backdrop, soft "
     "side light, shallow focus, one scuffed table edge",
     "one scuffed table edge"),
    ("35mm photo of [subject] off-center, low side light, shallow "
     "focus, muted film grain, one backlit cobweb strand",
     "one backlit cobweb strand"),
    ("Eye-level photo of [subject], plain wall, window light, "
     "shallow focus, one peeling paint curl",
     "one peeling paint curl"),
    ("50mm photo of [subject] off-center, plain backdrop, soft "
     "side light, shallow focus, diagonal backdrop shadow",
     "diagonal backdrop shadow"),
    ("85mm photo of [subject], golden-hour backlight, shallow "
     "focus, soft bokeh, one fallen leaf at frame edge",
     "one fallen leaf"),
    # --- weaker shapes the judge should punish ---
    ("Stunning beautiful realistic 8k masterpiece photo of "
     "[subject], highly detailed, one cracked plaster patch",
     "one cracked plaster patch"),
    ("50mm photo of a cat on a kitchen table, window light, "
     "shallow focus, steam curling off a mug",
     "steam curling off a mug"),
    ("A beautiful picture of anything, amazing light, perfect "
     "composition",
     "nice light"),
    ("[subject], photorealistic, ultra detailed, award winning, 8k",
     "detail"),
]

BANNED = ("beautiful", "stunning", "realistic", "photorealistic",
          "highly detailed", "ultra detailed", "8k", "masterpiece",
          "amazing", "perfect", "award winning")
# nouns that lock the prompt to one kind of scene / subject
SCENE_LOCKED = ("kitchen", "table", "mug", "doorway", "hinge",
                "cat", "boot", "leaf", "steam", "cobweb")
TECHNIQUE = ("35mm", "50mm", "85mm", "eye-level", "off-center",
             "side light", "window light", "backlight", "daylight",
             "shallow focus", "deep focus", "film grain", "grain",
             "bokeh", "plain wall", "plain backdrop")
# details big and ordinary enough for a model to actually render
CONCRETE = ("cracked plaster", "rust-flecked hinge", "scuffed",
            "peeling paint", "cobweb", "fallen leaf", "steam",
            "shadow", "patch", "edge", "curl")


def score(prompt, detail):
    """Score one candidate by the judge's criteria, in their order."""
    text = prompt.lower()
    d = detail.lower()
    entry = prompt + "\n" + detail
    s = 0.0

    # Gate first: an over-cap entry is invalid, whatever it says.
    if len(entry) > CAP:
        return -1000.0 - len(entry)

    # 1. Reusability: an explicit subject slot, no named subject, and
    #    as little scene-locking furniture as possible. A plain wall
    #    is the one backdrop most subjects already share.
    if "[subject]" in text:
        s += 40
    s -= 10 * sum(w in text for w in SCENE_LOCKED)
    if "plain wall" in text:
        s += 8
    # Paste-ready photographic grammar: lens, viewpoint, framing,
    # light direction, focus.
    s += 4 * sum(t in text for t in TECHNIQUE)
    if "photo of" in text:
        s += 6
    if "eye-level" in text:
        s += 6  # the viewpoint a believable picture is taken from
    if "warm" in text or "soft" in text:
        s += 4  # light quality/temperature, not just direction

    # 2. Exactly one concrete detail, named plainly on line 2 and
    #    forced by wording inside the prompt itself. It should be
    #    big/ordinary enough to render and belong to the scene the
    #    prompt already sets (a patch on the plain wall, lit by the
    #    window light raking across it).
    if d in text:
        s += 25
    s += 6 * sum(c in d for c in CONCRETE)
    if "plaster" in d and "wall" in text:
        s += 10  # detail lives on the backdrop the prompt names
    if "window light" in text and "plaster" in d:
        s += 6  # raking light is what makes the crack visible
    if "cobweb" in d:
        s -= 12  # creepy, and models drop a single strand
    if len(d.split()) < 2:
        s -= 20  # vague second lines name no visible thing

    # 4. Generic quality words are punished hard.
    s -= 25 * sum(b in text or b in d for b in BANNED)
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
    # higher judge-criteria score takes the game.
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

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else "output")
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
