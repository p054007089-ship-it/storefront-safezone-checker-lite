# Storefront Safe-Zone Checker Lite (MIT)

[![License: MIT](https://img.shields.io/badge/License-MIT-brightgreen.svg)](LICENSE)
[![Python: 3.9+ stdlib](https://img.shields.io/badge/Python-3.9%2B_zero_deps-blue.svg)](#quick-start)

A lightweight, **100% local**, zero-dependency Python 3.9+ validator for storefront cover PNG dimensions, aspect drift, file-size caps,
top-left corner-badge clutter scores, and **WCAG 2.1 text contrast ratios**.

<p align="center">
  <strong><a href="https://p054007089.itch.io/storefront-cover-safezone-studio" target="_blank" rel="noopener">Try the Free Safe-Zone Cover Studio on itch.io</a></strong>
  &nbsp;&middot;&nbsp;
  <a href="https://hocheung5.gumroad.com/l/storefront-cover-safezone-studio/LAUNCH" target="_blank" rel="noopener">Pro Studio: All 10 Sizes + Framing + 6 Themes + Batch ZIP CLI ($5.99 w/ Code LAUNCH, Reg. $7.99)</a>
</p>

## Lite vs. Pro

| Capability | Lite (this repo, MIT) | [Pro Studio ($5.99 w/ `LAUNCH`, Reg. $7.99)](https://hocheung5.gumroad.com/l/storefront-cover-safezone-studio/LAUNCH) |
| :--- | :---: | :---: |
| Corner-badge clutter scorer & dimension/size validator CLI | Included | Included |
| WCAG 2.1 contrast ratio checker CLI | Included | Included |
| Browser safe-zone preview & 315x250 shelf check | 2 free sizes on itch.io | **All 10 sizes offline** |
| **6 theme palettes + Browser Bar framing + headline/pill overlay** | — | **Included** |
| **Batch 10-size ZIP exporter** (browser + Python CLI) + contact sheet | — | **Included** |

## Quick start

```
python3 cover_lite.py check-safezone samples/clean_tile_630x500.png --width 630 --height 500 --badge-w 90 --badge-h 48
python3 cover_lite.py contrast #F8FAFC #0B1220
python3 -m unittest discover -s tests -v
```

## Honest scope

Supports 8-bit non-interlaced PNG input in Python stdlib only. Corner clutter scoring is a deterministic luminance variance + edge-density heuristic (review covers by eye before publishing). Zero generative AI art, zero uploads. AI coding and writing assistants were used during authoring. MIT licensed.

Sample images (samples/*.png) are original procedural graphics released under CC0 1.0 Universal. Zero generative AI art was used.
