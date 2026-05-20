"""
Validate that a generated .pptx has not drifted from the Saltworks master template.

Checks (XML canonical-form comparison, not byte-for-byte):
  1. theme1.xml semantically identical.
  2. slideMaster1.xml semantically identical.
  3. All slideLayout*.xml semantically identical.

Canonical (c14n) comparison ignores whitespace and attribute order differences
introduced when python-pptx re-serializes XML, but catches any real change to
colors, fonts, fills, placeholders, or layout structure.

Exit 0 = pass. Exit non-zero = drift detected.

Usage:
    python validate_theme.py <output.pptx>
    python validate_theme.py <output.pptx> --template <custom_template.pptx>
"""

import argparse
import hashlib
import sys
import zipfile
from io import BytesIO
from pathlib import Path

from lxml import etree

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_TEMPLATE = SCRIPT_DIR.parent / "assets" / "templates" / "SW_Deck_Template_2026.pptx"

CHECKED_PATHS_EXACT = [
    "ppt/theme/theme1.xml",
    "ppt/slideMasters/slideMaster1.xml",
]
CHECKED_PATH_PREFIX = "ppt/slideLayouts/slideLayout"


def canonical_hash(zf, name):
    with zf.open(name) as f:
        raw = f.read()
    tree = etree.parse(BytesIO(raw))
    buf = BytesIO()
    tree.write_c14n(buf)
    return hashlib.sha256(buf.getvalue()).hexdigest()


def collect_checked(zf):
    names = set(zf.namelist())
    result = {}
    for p in CHECKED_PATHS_EXACT:
        if p in names:
            result[p] = canonical_hash(zf, p)
    for n in sorted(names):
        if n.startswith(CHECKED_PATH_PREFIX) and n.endswith(".xml"):
            result[n] = canonical_hash(zf, n)
    return result


def main():
    parser = argparse.ArgumentParser(description="Validate Saltworks deck against master template.")
    parser.add_argument("output", help="Path to the generated .pptx to validate.")
    parser.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="Template path.")
    args = parser.parse_args()

    output_path = Path(args.output)
    template_path = Path(args.template)

    if not output_path.exists():
        print(f"FAIL: output not found: {output_path}", file=sys.stderr)
        sys.exit(2)
    if not template_path.exists():
        print(f"FAIL: template not found: {template_path}", file=sys.stderr)
        sys.exit(2)

    with zipfile.ZipFile(template_path) as zt, zipfile.ZipFile(output_path) as zo:
        t_hashes = collect_checked(zt)
        o_hashes = collect_checked(zo)

    drift = []
    missing_in_output = []
    for path, t_hash in t_hashes.items():
        if path not in o_hashes:
            missing_in_output.append(path)
        elif o_hashes[path] != t_hash:
            drift.append(path)

    if drift or missing_in_output:
        print("FAIL: theme drift detected (canonical XML mismatch).", file=sys.stderr)
        for p in drift:
            print(f"  modified: {p}", file=sys.stderr)
        for p in missing_in_output:
            print(f"  missing in output: {p}", file=sys.stderr)
        sys.exit(1)

    print(f"PASS: {len(t_hashes)} theme/master/layout files semantically match template.")
    sys.exit(0)


if __name__ == "__main__":
    main()
