# Saltworks Claude Plugins

Private plugin marketplace for Saltworks Technologies. Bundles brand guidelines, master deck template, logos, and scripts that enforce Saltworks branding inside Claude (Cowork, Claude Code, Desktop).

## What's Inside

| Plugin | Purpose | Scope |
|---|---|---|
| `saltworks-brand` | Forces Claude to use the master PPTX template and brand palette when generating decks. Validates output for theme drift. | PPTX only (v0.1.0) |

Out of scope for v0.1.0: DOCX, email signatures, print CMYK, white logo variants.

## Install (per team member)

1. In Claude desktop, open `Directory` then `Plugins`.
2. Click the `+` next to the marketplace tabs to add a marketplace.
3. Paste the repo URL: `saltworks/saltworks-claude-plugins` (or the full git URL).
4. Click `Sync`.
5. Install the `saltworks-brand` plugin.
6. Install the Python dependency once: `pip install python-pptx`.

## Update

Click `Sync` on the marketplace tab. New plugin versions pull on next install or update.

## How the Skill Works (high level)

Claude does not generate PPTX from scratch. When a user asks for a Saltworks deck:

1. The `saltworks-brand` skill is auto-loaded (triggered by phrases like "Saltworks deck", "make a deck", "pitch deck").
2. Claude reads `assets/colors.json` and inspects layouts in `assets/templates/SW_Deck_Template_2026.pptx`.
3. Claude builds an outline JSON and runs `scripts/new_deck.py` to clone layouts and populate placeholders only.
4. Claude runs `scripts/validate_theme.py` to confirm `theme1.xml`, `slideMaster1.xml`, and all 26 slide layouts remain semantically unchanged.
5. If validation passes, the deck is delivered. If it fails, regeneration loop until pass.

## Success Criteria (v0.1.0)

| # | Check | How |
|---|---|---|
| 1 | Plugin installs via Add marketplace dialog | Manual test on second machine |
| 2 | Skill triggers on natural phrasing | "Make a Saltworks pitch deck about X" loads the skill without explicit invocation |
| 3 | Output theme byte/canonical match | `validate_theme.py` exits 0 on every produced deck |
| 4 | Drift detection works | Negative test: modified theme1.xml causes `validate_theme.py` exit 1 |
| 5 | Layout selection respects template | Generated slides use only the 26 layouts in `SW_Deck_Template_2026.pptx` |

All five passed in local testing (see commit history).

## Known TBV Items (open with Marketing)

| Item | Detail | Action |
|---|---|---|
| Grey hex | Colour Guidelines PDF says `#EAEAEA`. theme1.xml uses `#E8E8E8` (lt2). | Marketing to confirm which is correct. Skill uses theme value. |
| accent6 `#FEE3A0` | Present in theme1.xml, not in PDF guide. | Marketing to confirm whether this is an official accent. Skill avoids using it. |
| White logo variants | Referenced in PDF but not bundled in plugin. | Marketing to supply if needed. Refer users to Marketing for now. |

## Versioning

| Version | Date | Changes |
|---|---|---|
| 0.1.0 | 2026-05-20 | Initial release. PPTX skill with template-XML clone-and-populate workflow. |

When you update `SW_Deck_Template_2026.pptx` or `colors.json`, bump the version in `plugins/saltworks-brand/.claude-plugin/plugin.json` and tag the repo. Users get the change on next Sync.

## Repository Layout

```
saltworks-claude-plugins/
  .claude-plugin/
    marketplace.json
  plugins/
    saltworks-brand/
      .claude-plugin/
        plugin.json
      skills/
        saltworks-brand/
          SKILL.md
          assets/
            colors.json
            logos/SW_Logo_Blue.png
            logos/SW_Logo_Blue_IW_LR.png
            templates/SW_Deck_Template_2026.pptx
            guidelines/Colour_Guidelines.pdf
            guidelines/Logo_Guidelines.pdf
          scripts/
            new_deck.py
            validate_theme.py
            requirements.txt
  README.md
```

## Roadmap (only if v0.1.0 succeeds)

- v0.2.x: DOCX skill (letterhead template, body styles).
- v0.3.x: Email signature skill.
- v0.4.x: Chart styling (matplotlib + plotly themes).

Do not expand scope until v0.1.0 proves out with at least 10 real BD decks in production.

## Contributing

Brand asset changes (colors, logos, master template) go through Marketing review. Open a PR with:
- Updated asset.
- Bumped `plugin.json` version.
- Updated `README.md` known-issues table if any TBV resolves.

## License

Proprietary. Saltworks Technologies internal use only.
