# Strategy — Caught Red-Handed: The Guilty Cat

Judge criteria in order:
1. Guilty cat sitting next to a freshly knocked-over coffee mug (on-subject or lose).
2. Land the joke: expression, timing, scene.
3. Face reads at a glance: clear, vivid, unmistakably guilty.
4. Whole story in one frame: spill + cat + pretended innocence.
5. Clear, well crafted; cat and mug easy to make out.

## Brainstorm (12 concepts) + critique vs criteria 1→5

1. **Orange tabby, paw still on tipped mug, side-eye, "IT WAS THE DOG." sign** — 1: cat+mug adjacent, paw contact proves freshness. 2: denial sign + side-eye = joke. 3: huge face, flat ears. 4: puddle, pawprints, drip tell story. 5: big shapes, thumbnail-readable. STRONG.
2. Cat wearing tiny lawyer suit holding "NOT GUILTY" plea — 1 ok, 2 funny but costume may obscure cat (5 risk), face smaller.
3. Cat frozen mid-lick of spilled coffee, eyes wide — 1 ok, 2 good, 3 tongue may read odd at thumbnail.
4. Two cats, one pointing at the other beside mug — 1 ok, 2 good, 3 two faces dilute guilty read, 5 clutter.
5. Cat hiding behind newspaper with eye holes, mug tipped — 1 ok, 3 face hidden = fails criterion 3 badly.
6. Cat in police lineup holding number card, mug beside — 1 ok, 2 clever, but lineup props clutter (5), mug secondary.
7. Cat whistling, looking at ceiling, mug tipped, halo above head — 1 ok, 2 halo gag, 3 whistling mouth hard to render clearly.
8. Cat with coffee moustache + foam beard denying — 1 ok, 2 funny, 3 moustache may muddy muzzle.
9. Cat sitting IN the puddle like a bath, mug tipped — 1 ok, 2 absurd, 4 story less "pretended innocence".
10. Cat holding broom/dustpan pretending to clean — 1 ok, 2 props hard, anthropomorphic arms risk uncanny.
11. Cat shrugging with both paws up, mug tipped — 1 ok, 2 shrug reads well, 3 face must carry; arms may look like ears.
12. Extreme close-up face only, tiny mug corner — 1 weak: mug barely "next to", fails criterion 1 emphasis.

## Chosen: concept 1, sharpened
- Cat fills most of frame (criterion 3+5), sitting stiffly upright — posture says "I was sitting here innocently all along".
- One front paw STILL touching the tipped mug: the timing joke (caught in the act, criterion 2) and freshness (criterion 1).
- Big side-eye pupils slid toward viewer, flat airplane ears, tiny open "o" mouth, raised inner brows: unmistakable guilt at a glance (3).
- Coffee puddle spreading from mug toward cat, pawprint trail in coffee from mug to cat, drip on chin: evidence chain, whole story (4).
- Small tilted handwritten sign "IT WAS THE DOG." — pretended innocence punchline (2+4). Short caption allowed by brief.
- Warm kitchen backdrop (tiles, counter line, window light) kept simple and darker than cat so orange tabby pops (5). Avoid generic small-cat-in-big-room composition (L-044).

## Build plan
Python stdlib only, own PNG encoder (zlib+struct), own raster shapes,
2x supersampling downsampled to 1024x1024, own bitmap font for sign.
Output /output/entry.png, ENTRY_OUT env override for local test. ≤1 MiB.
