"""
Generate a Saltworks-branded deck by cloning slide layouts from the master template
and populating their existing placeholders.

Strict rules enforced:
  - Always start from SW_Deck_Template_2026.pptx (never blank).
  - Only fill existing placeholders. Never create new shapes.
  - Do not touch theme1.xml, slideMaster1.xml, or any slideLayout*.xml.
  - On exit, theme + master + layouts must remain byte-identical
    (verify with validate_theme.py).

Outline JSON format:
    {
      "slides": [
        {
          "layout_index": 0,
          "placeholders": {
            "0": "Deck Title",
            "1": "Subtitle line"
          }
        },
        ...
      ]
    }

Placeholder keys may be either the placeholder index (string of int) or the
placeholder name. Inspect a layout's placeholders with:

    python -c "from pptx import Presentation; \
        p=Presentation('../assets/templates/SW_Deck_Template_2026.pptx'); \
        [print(i, l.name, [(ph.placeholder_format.idx, ph.name) for ph in l.placeholders]) \
        for i, l in enumerate(p.slide_layouts)]"

Usage:
    python new_deck.py outline.json output.pptx
    python new_deck.py outline.json output.pptx --template <custom_template.pptx>
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from pptx import Presentation
except ImportError:
    print("ERROR: python-pptx not installed. Run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(2)

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_TEMPLATE = SCRIPT_DIR.parent / "assets" / "templates" / "SW_Deck_Template_2026.pptx"


def fill_placeholder(slide, key, value):
    """Match by placeholder index (int-string) first, then by name."""
    for ph in slide.placeholders:
        if str(ph.placeholder_format.idx) == str(key):
            ph.text = value
            return True
    for ph in slide.placeholders:
        if ph.name == key:
            ph.text = value
            return True
    return False


def build_deck(template_path: Path, outline: dict, output_path: Path):
    prs = Presentation(str(template_path))

    # Remove any pre-existing slides in the template (keep layouts and master).
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        rId = sldId.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        prs.part.drop_rel(rId)
        sldIdLst.remove(sldId)

    warnings = []
    for i, spec in enumerate(outline.get("slides", [])):
        idx = spec.get("layout_index")
        if idx is None or idx < 0 or idx >= len(prs.slide_layouts):
            print(f"ERROR: slide {i}: invalid layout_index {idx}. "
                  f"Template has {len(prs.slide_layouts)} layouts (0..{len(prs.slide_layouts)-1}).",
                  file=sys.stderr)
            sys.exit(3)
        layout = prs.slide_layouts[idx]
        slide = prs.slides.add_slide(layout)

        for key, value in (spec.get("placeholders") or {}).items():
            ok = fill_placeholder(slide, key, value)
            if not ok:
                warnings.append(f"slide {i} (layout {idx} '{layout.name}'): no placeholder matched '{key}'")

    prs.save(str(output_path))

    if warnings:
        print("WARNINGS (unmatched placeholders, content NOT inserted):", file=sys.stderr)
        for w in warnings:
            print(f"  - {w}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="Generate a Saltworks-branded deck.")
    parser.add_argument("outline", help="Path to outline JSON.")
    parser.add_argument("output", help="Path to output .pptx.")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="Master template path.")
    args = parser.parse_args()

    template_path = Path(args.template)
    if not template_path.exists():
        print(f"ERROR: template not found: {template_path}", file=sys.stderr)
        sys.exit(2)

    with open(args.outline) as f:
        outline = json.load(f)

    build_deck(template_path, outline, Path(args.output))
    print(f"OK: wrote {args.output}")


if __name__ == "__main__":
    main()
