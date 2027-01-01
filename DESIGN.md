# Framework surfaces
Apply this guide to docs, tools, opt-in starters and host update prompts only.<br>
Apps keep their own visual language.<br>
Use warm neutral surfaces, strong text and small areas of gold.<br>
Keep every action readable without color, a mouse or motion.<br>
Translate [one token file](docs/design/tokens.json) inside each template.

## Palette

Use canvas for the page and surface for grouped content. Ratios below were recomputed from linearized sRGB relative luminance against canvas, except accent which uses #1A1712 text. Values are light then dark. Dashes indicate backgrounds.

Token | Light | Dark | Contrast
---|---|---|---
canvas | #FBFAF7 | #14120E | —
surface | #FFFFFF | #1E1B16 | —
text | #1A1712 | #F3EFE6 | 17.12 / 16.30
text_muted | #6B6558 | #A59D8C | 5.55 / 6.95
control_border | #8C8574 | #7A7362 | 3.52 / 3.97
accent | #E3A820 | #F0BC42 | 8.41 / 10.19
accent_text | #855B00 | #F0BC42 | 5.76 / 10.67
focus | #A87400 | #F0BC42 | 3.90 / 10.67
success | #1F7A4D | #58C48C | 5.09 / 8.63
warning | #B84A0E | #FF9152 | 5.00 / 8.39
danger | #B4232F | #FF7B82 | 6.24 / 7.49
info | #1F62B8 | #7DB2FF | 5.75 / 8.63

Never set white text on gold (2.12 to one in light mode). Light gold against canvas is only 2.03 to one. Outline controls, label states and use a distinct icon. Reserve orange for warnings. Check actual adjacent colors after any change. Use at least 4.5 to one for ordinary text and 3 to one for controls and focus. Prefer main text with an adjacent status icon if a pair fails.

## Type and space

Use system fonts by default. Recommend [Inter](https://github.com/rsms/inter/blob/353b61b9f4430d5f420d56605a6e7993e0941470/LICENSE.txt) for docs and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono/blob/19371302b95d218af43299bce79ddbddd0bc364d/OFL.txt) for code and traces. Both licence files state SIL Open Font License 1.1. Retain notices when distributing. Fall back to system equivalents without blocking launch.

Role | pt/line | Weight
---|---|---
Caption | 12/16 | 400
Metadata | 13/18 | 400
Tool | 14/20 | NaN
Reading | 16/24 | 400
Lead | 18/26 | 500
Section | 22/28 | 600
Page | 28/34 | 600
Title | 36/42 | 700

Use 2, 4, 8, 12, 16, 20, 24, 32, 40, 48 and 64 for spacing. Use 8 within a group, 16 between groups and 32 between sections. Radii are 4, 6, 10, 14 and full. Reserve full for compact status markers. Phone template targets are at least 44 pt on iOS and 48 dp on Android. Allow text scaling, wrapping, keyboard traversal, visible focus, reduced motion and both appearances in every starter.

## Tools and templates

Docs pages lead with a working command, target and pin. Put failure remedies beside steps. Keep body lines near 70 characters. Every starter demonstrates the same content hierarchy, focus order and empty, denied and success states through its selected host. No runtime dependency on these tokens. A default update request uses an OS panel or app-provided presenter. Name the publisher, current and offered versions, size and restart impact. Offer defer and confirm. Preserve focus and show verification failure without an install action.

CLI uses plain output when redirected, NO_COLOR is set or no-color mode is selected. Use one updating line only on interactive terminals and one final duration. Align short tables, wrap long fields and never truncate IDs. Show error code and operation, cause, concrete fix and guide URL in reading order. Example — GB102 Android build stopped. The selected adapter has no Android recipe. Select a tested adapter or remove Android. See the compatibility guide.

`--json` emits one versioned object on stdout with ok, code, operation, target, data, cause, fix and docs. Stream long-lived commands as one such object per line with a sequence. No prompts, escape sequences or mixed progress. Exit 0 success, 1 operation failure, 2 usage or schema, 3 missing tool or unsupported target, 4 permission, 5 integrity, 130 interrupted.

The development-only overlay groups errors by code and location, keeps the first cause visible and links to the relevant trace. Inspector groups bounded logs, permission decisions and timed calls by request ID. Show provider, target, queue delay, execution time, result and redacted reason. Never collect secrets or raw arguments. Stop collection on detach. Use the chosen host for presentation.

## Do and avoid

Do | Avoid
---|---
Use neutral canvas | Gold page fills
Use dark text on gold | White text on gold
Label warnings | Color-only meaning
Show keyboard focus | Hover-only actions
Use system type first | Blocking font downloads
Keep touch targets generous | Shrinking the hit area
Use logical reading order | Focus jumps on refresh
Give a specific remedy | Raw stack dumps first
Expose measured costs | Unlabelled trend lines
Offer defer | Automatic restart on a prompt

## Open questions

Which hosts need an app-provided accessible update presenter? M9-12 verifies the result.
