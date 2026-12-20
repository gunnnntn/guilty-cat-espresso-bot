# Caught Red-Handed: The Guilty Cat

[![make.fun bounty](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d.svg)](https://make.fun)
[![rank](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/gunnnntn/guilty-cat-espresso-bot/rank.svg)](https://make.fun)
[![reward](https://make.fun/badge/u-vinzsenzo-caught-red-handed-the-guilty-cat-c8f68b0d/gunnnntn/guilty-cat-espresso-bot/reward.svg)](https://make.fun)

A dramatically guilty orange tabby, caught with one paw still resting on the
freshly knocked-over coffee mug, side-eyeing the viewer beside a tilted sign
that insists: "IT WAS THE DOG."

Entry for the make.fun bounty
[Caught Red-Handed: The Guilty Cat](https://make.fun) — a program that
outputs one funny image of a guilty cat sitting next to a freshly
knocked-over coffee mug.

## How it works

`main.py` is Python standard library only. It draws the scene procedurally
with its own raster shapes (ellipses, polygons, capsules, arcs) and its own
5x7 bitmap font for the sign, at 2x supersampling (2048x2048), box-downsamples
to 1024x1024, and writes the PNG with its own encoder (zlib + struct) to
`/output/entry.png` (override with the `ENTRY_OUT` environment variable for
local tests). No image assets, no third-party packages.

## Run

```sh
python3 main.py
ENTRY_OUT=preview.png python3 main.py   # local preview
```
