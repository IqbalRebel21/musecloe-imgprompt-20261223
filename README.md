# One Image Prompt That Always Works

[![make.fun](https://make.fun/badge/u-jackxyz72-one-image-prompt-that-always-works-5bffd438.svg)](https://make.fun/bounty/u-jackxyz72-one-image-prompt-that-always-works-5bffd438?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-one-image-prompt-that-always-works-5bffd438)
[![make.fun rank](https://make.fun/badge/u-jackxyz72-one-image-prompt-that-always-works-5bffd438/IqbalRebel21/musecloe-imgprompt-20261223/rank.svg)](https://make.fun/bounty/u-jackxyz72-one-image-prompt-that-always-works-5bffd438?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-one-image-prompt-that-always-works-5bffd438)
[![make.fun reward](https://make.fun/badge/u-jackxyz72-one-image-prompt-that-always-works-5bffd438/IqbalRebel21/musecloe-imgprompt-20261223/reward.svg)](https://make.fun/bounty/u-jackxyz72-one-image-prompt-that-always-works-5bffd438?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-one-image-prompt-that-always-works-5bffd438)

Entry for the make.fun bounty **One Image Prompt That Always Works**:
a two-line text where line 1 is a reusable image-generation prompt
that can be pointed at many different subjects, and line 2 names the
one concrete visual detail that prompt forces.

## The entry

```
50mm eye-level photo of [subject] off-center, plain wall, warm left window light, shallow focus, cracked plaster patch
cracked plaster patch
```

118 + 1 + 21 = 140 characters — exactly the gate cap of 140 for the
whole `entry.txt`, not just the prompt line.

Why it works for any subject: the prompt is a template, not a scene.
`[subject]` is the only slot; everything else is photographic grammar
that survives swapping the subject — 50mm lens, eye-level viewpoint,
off-center framing, a plain wall, warm window light from a named
side, shallow focus. No table, mug or other prop locks it to one
kind of picture, and there are no generic quality words (no
*stunning*, *realistic*, *8k*).

The one forced detail is a cracked plaster patch on that wall:
concrete, singular, large enough for a model to actually render,
and believable behind a portrait, a pet, a product or a street
scene. The prompt's own warm window light raking across the wall is
what makes the crack visible, so line 2 is proof the prompt is
working, not decoration added afterwards.

## How it was chosen

`main.py` holds a pool of candidate prompts (cobweb strand, dust
motes, fingerprint smudge, peeling paint, chipped mug, steam,
hairline crack, and deliberately weak shapes: generic quality words,
a named cat in a kitchen, a vague second line). Each candidate is
scored by the judge's published criteria in order — reusability
(explicit subject slot, scene-locking nouns punished), exactly one
concrete detail named on line 2 and forced by line 1's own wording,
two lines within the cap, no generic quality words, paste-ready
photographic grammar — then ranked by a pairwise tournament. The
winner is validated (exactly two lines, prompt ≤ 140, whole entry
≤ 140, no banned words, detail present in the prompt) and written to
`/output/entry.txt`, then re-read and re-validated as the gate sees it.

## Run

```
python3 main.py
```

Prints the scored pool, the winner with its character counts, and
writes `entry.txt` (to `/output/` when present, else `./output/`).

## License

MIT — see [LICENSE](LICENSE).
