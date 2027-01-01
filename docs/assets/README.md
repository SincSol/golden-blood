# README artwork

Original Golden Blood pixel-art posters, using the warm charcoal and gold direction
in the [proposed design guide](https://github.com/SincSol/golden-blood/blob/planning/v1/DESIGN.md).
Blood's README inspired the centered introduction and motion-led presentation;
these images do not reuse its logo, animation or video.

- `golden-blood-hero.gif`: golden pixel droplet with a gentle sheen, 5.76-second loop.
- `golden-blood-hero.png`: static poster with the same content.
- `architecture.png`: matching pixel poster of the proposed framework responsibilities.
- `golden-mark.svg`: transparent pixel droplet, generated from the same sprite as the header.

Both posters use an original 5 × 7 pixel alphabet and integer-aligned geometry.
The hollow drop has a symmetric contour, stepped gold facets and no lettering.
Its background is plain: no grid, rings, brackets or particles. The only animation
is a subtle sheen confined to the drop. The SVG uses the same pixel silhouette.
README badges retain the matching gold and charcoal palette.

To regenerate, use Python 3 and Pillow (tested with 12.1.1). From the repository root:

```sh
python3 tools/render_readme_assets.py
```

No installed fonts, external images or network requests are required. Artwork
dependencies are not framework runtime dependencies.

The header uses decorative motion only; all essential content is also written in
the README. GitHub README images cannot provide a custom pause control, so a
static alternative is linked immediately below the introduction.
