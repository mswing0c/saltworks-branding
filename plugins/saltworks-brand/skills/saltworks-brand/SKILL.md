---
name: saltworks-brand
description: Enforces Saltworks Technologies brand guidelines for ALL deliverables. MUST be used whenever the user asks to create, generate, build, or update a PowerPoint deck, slides, presentation, .pptx, pitch deck, proposal deck, status deck, internal deck, or BD deck for Saltworks. Also use whenever brand colors, brand fonts, Saltworks Blue, logos, or the Saltworks deck template are referenced. Triggers include the phrases "Saltworks deck", "SW deck", "brand deck", "make a deck", "pitch deck", "BD deck", "marketing deck", "proposal deck", or any mention of the SW Deck Template 2026.
---

# Saltworks Brand Enforcement

This skill makes Claude obey the Saltworks brand guidelines when generating PowerPoint content. The core rule: never generate slides from scratch. Always start from the master template and only populate placeholders.

## Hard Rules (do not violate)

1. **Never generate a .pptx from scratch.** No `pptxgenjs`, no blank `python-pptx.Presentation()`. Always open `assets/templates/SW_Deck_Template_2026.pptx` as the starting point.
2. **Never add new shapes to slides.** Populate existing placeholders only. If a layout has no placeholder for the content you need, choose a different layout. Do not invent shapes, text boxes, or images outside the layout.
3. **Never modify the theme.** `ppt/theme/theme1.xml`, `ppt/slideMasters/slideMaster1.xml`, and all `ppt/slideLayouts/slideLayout*.xml` must remain byte-identical between template and output.
4. **Always run `scripts/validate_theme.py` on the output before delivering.** If validation fails, fix and retry. Do not deliver a deck that fails validation.
5. **Use the bundled fonts.** Headings: Aptos Display. Body: Aptos. Both ship with Microsoft 365 by default. Do not specify any other font family in code.

## Workflow

For any deck request:

1. Read `assets/colors.json` for the color palette.
2. Read `assets/templates/SW_Deck_Template_2026.pptx` (25 layouts, 1 master).
3. Build an outline as JSON: `[{"layout_index": N, "placeholders": {"name_or_idx": "text"}}, ...]`.
4. Run `scripts/new_deck.py outline.json output.pptx`.
5. Run `scripts/validate_theme.py output.pptx`. Must pass.
6. Deliver the .pptx to the user.

The template has 25 layouts. Inspect them first with `python -c "from pptx import Presentation; p=Presentation('assets/templates/SW_Deck_Template_2026.pptx'); [print(i, l.name, [ph.placeholder_format.idx for ph in l.placeholders]) for i, l in enumerate(p.slide_layouts)]"` so you pick the right layout for each slide.

## Color Usage

Source of truth: `assets/colors.json` (which mirrors theme1.xml).

| Role | Hex | Use |
|---|---|---|
| Saltworks Blue | #0878AE | Headings, accents, primary brand color |
| Accent Yellow | #FDB913 | Emphasis only, never dominant, never on white |
| Light Blue | #6EC1E4 | Accent only |
| Soft Blue | #A4CFDF | Accent only |
| Deep Navy | #131D44 | Backgrounds, charts |
| Grey | #E8E8E8 | Theme grey (per theme1.xml) |
| White | #FFFFFF | Pair with blue |
| Black | #000000 | Body text (note: theme uses #171717 near-black) |

Do not introduce other colors. Do not use gradients.

## Logo Rules

| Logo file | Use case | Limit |
|---|---|---|
| `assets/logos/SW_Logo_Blue_IW_LR.png` | Title slides, letterheads, deck covers | One use per deck |
| `assets/logos/SW_Logo_Blue.png` | Footers, body pages, repeated branding | Anywhere body uses it |

Do not alter logos: no shadows, no gradients, no recoloring, no proportion changes. White logo variants exist for dark backgrounds but require Marketing approval before use, and they are not bundled in this plugin.

## Layout Naming Convention

Inspect layout names in the template before assuming which to use. Typical roles:

- Layout 0: Title slide (use IW+LR logo here)
- Layout 1+: Section breaks, content layouts, two-column, image-left, etc.

Always inspect with the python snippet above. Layout indices may shift if the template is updated.

## TBV (open with Marketing)

- Grey: PDF guide says `#eaeaea`, theme1.xml uses `#E8E8E8`. Theme wins until Marketing confirms.
- accent6 `#FEE3A0` (pale yellow) exists in theme1.xml but not in the Colour Guidelines PDF. Do not use until clarified.

## What This Skill Does NOT Cover

- DOCX brand enforcement (out of scope for v0.1.0).
- Email signature formatting (out of scope).
- Print CMYK conversion (refer user to Marketing).
- Logo files for non-standard variants (refer user to Marketing).
