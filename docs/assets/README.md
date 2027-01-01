# README artwork

Original Golden Blood artwork, using the warm charcoal and gold direction in the
[proposed design guide](https://github.com/SincSol/golden-blood/blob/planning/v1/DESIGN.md).
Blood's README inspired the centered introduction and motion-led presentation;
these images do not reuse its logo, animation or video.

- `golden-blood-hero.gif`: 72-frame orbital animation, 5.76-second loop.
- `golden-blood-hero.png`: static alternative with the same content.
- `architecture.png`: conceptual responsibilities in the proposed framework.
- `golden-mark.svg`: scalable, transparent droplet mark.

To regenerate, use Python 3, Pillow (tested with 12.1.1) and installed DejaVu Sans
regular, bold and monospace fonts. From the repository root:

```sh
python3 tools/render_readme_assets.py
```

On systems without the default Linux font directory, set `GOLDEN_FONT_DIR` to the
directory containing `DejaVuSans.ttf`, `DejaVuSans-Bold.ttf` and
`DejaVuSansMono.ttf`. Fonts are read locally and are not bundled in this repository.
The renderer makes no network requests. Artwork dependencies are not framework
runtime dependencies.

The header uses decorative motion only; all essential content is also written in
the README. GitHub README images cannot provide a custom pause control, so a
static alternative is linked immediately below the introduction.
